import {
  Component,
  ElementRef,
  inject,
  signal,
  computed,
  viewChild,
  DestroyRef,
} from '@angular/core';

import {
  FormControl,
  ReactiveFormsModule,
  Validators,
} from '@angular/forms';

import { JsonPipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { finalize } from 'rxjs';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';

import {
  Chat as ChatService,
  AgentStep,
  ChatResponse,
  ApprovalDecision,
} from '../../core/chat';

import { Auth } from '../../core/auth';
import { Notify } from '../../core/notify';
import { Navbar } from '../../shared/navbar/navbar';


type ApprovalState =
  | 'pending'
  | 'approved'
  | 'rejected'
  | 'unknown';

interface ApprovalDetails {
  interruptId: string;
  tool?: string;
  query?: string;
  args?: Record<string, unknown>;
  state: ApprovalState;
}

interface ChatMessage {
  id: number;
  from: 'user' | 'agent';
  text: string;
  steps?: AgentStep[];
  approval?: ApprovalDetails;
  error?: boolean;
}

@Component({
  selector: 'app-chat',
  imports: [
    ReactiveFormsModule,
    JsonPipe,
    Navbar,
  ],
  templateUrl: './chat.html',
  styleUrl: './chat.css',
})
export class Chat {

  private readonly chatService = inject(ChatService);
  private readonly auth = inject(Auth);
  private readonly notify = inject(Notify);
  private readonly destroyRef = inject(DestroyRef);

  private readonly messagesBox =
    viewChild<ElementRef<HTMLDivElement>>('messagesBox');

  private messageId = 0;

  readonly messages = signal<ChatMessage[]>([]);

  readonly loading = signal(false);

  readonly activeDecision =
    signal<ApprovalDecision | null>(null);

  readonly role = this.auth.getRole();

  readonly pendingApproval = computed(() =>
    this.messages().find(
      message => message.approval?.state === 'pending'
    )?.approval ?? null
  );

  readonly unresolvedApproval = computed(() =>
    this.messages().some(
      message =>
        message.approval?.state === 'pending' ||
        message.approval?.state === 'unknown'
    )
  );

  readonly inputBlocked = computed(() =>
    this.loading() || this.unresolvedApproval()
  );

  readonly prompt = new FormControl('', {
    nonNullable: true,
    validators: [Validators.required],
  });


  // Send a new prompt to the agent

  send(): void {

    const text = this.prompt.value.trim();

    if (!text || this.inputBlocked()) {
      return;
    }

    this.addMessage({
      from: 'user',
      text,
    });

    this.prompt.reset();
    this.setLoading(true);

    this.chatService.send(text)
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.setLoading(false))
      )
      .subscribe({

        next: res => {
          this.handleResponse(res);
        },

        error: (err: HttpErrorResponse) => {
          this.handleHttpError(err);
        },

      });
  }


  // Approve or reject a pending operation

  submitApproval(
    interruptId: string,
    decision: ApprovalDecision
  ): void {

    const pending = this.pendingApproval();

    if (
      this.loading() ||
      !pending ||
      pending.interruptId !== interruptId
    ) {
      return;
    }

    this.activeDecision.set(decision);
    this.setLoading(true);

    this.chatService.resume(interruptId, decision)
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => {
          this.activeDecision.set(null);
          this.setLoading(false);
        })
      )
      .subscribe({

        next: res => {

          if (res.status === 'error') {

            // The backend may have consumed the interrupt
            // before encountering an execution error.

            this.updateApprovalState(
              interruptId,
              'unknown'
            );

            this.handleResponse(res);
            return;
          }

          this.updateApprovalState(
            interruptId,
            decision === 'approve'
              ? 'approved'
              : 'rejected'
          );

          this.handleResponse(res);
        },

        error: (err: HttpErrorResponse) => {

          // Do not automatically retry a modification.
          // The backend might already have executed it.

          this.updateApprovalState(
            interruptId,
            'unknown'
          );

          this.handleHttpError(err);
        },

      });
  }


  // Handle all backend response types

  private handleResponse(res: ChatResponse): void {

    const steps = (res.steps ?? []).filter(
      step => step.type !== 'message'
    );

    switch (res.status) {

      case 'completed':

        this.addMessage({
          from: 'agent',
          text: res.response ?? 'No answer returned.',
          steps,
        });

        break;


      case 'approval_required':

        if (!res.interrupt_id) {

          const message =
            'Invalid approval response: missing interrupt ID.';

          this.addMessage({
            from: 'agent',
            text: message,
            steps,
            error: true,
          });

          this.notify.error(message);

          break;
        }

        this.addMessage({
          from: 'agent',
          text:
            res.response ??
            'Please review the operation before proceeding.',
          steps,
          approval: this.extractApproval(
            res.interrupt_id,
            steps
          ),
        });

        break;


      case 'error':

        const errorMessage =
          res.error ??
          res.response ??
          'Agent execution failed.';

        this.addMessage({
          from: 'agent',
          text: errorMessage,
          steps,
          error: true,
        });

        this.notify.error(errorMessage);

        break;


      default:

        this.addMessage({
          from: 'agent',
          text: 'Unexpected response from the server.',
          error: true,
        });
    }

    this.syncPromptState();
  }


  // Extract operation details for the approval card

  private extractApproval(
    interruptId: string,
    steps: AgentStep[]
  ): ApprovalDetails {

    const approvalStep = [...steps].reverse().find(
      step =>
        step.type === 'approval_required' ||
        step.step === '__interrupt__'
    );

    const lastToolCall = [...steps].reverse().find(
      step => step.type === 'tool_call'
    );

    const args =
      approvalStep?.args ??
      lastToolCall?.args;

    const query =
      approvalStep?.query ??
      (
        typeof args?.['query'] === 'string'
          ? args['query']
          : undefined
      );

    return {
      interruptId,
      tool: approvalStep?.tool,
      query,
      args: approvalStep?.args,
      state: 'pending',
    };
  }


  // Update the original approval card

  private updateApprovalState(
    interruptId: string,
    state: ApprovalState
  ): void {

    this.messages.update(messages =>
      messages.map(message => {

        if (
          !message.approval ||
          message.approval.interruptId !== interruptId
        ) {
          return message;
        }

        return {
          ...message,
          approval: {
            ...message.approval,
            state,
          },
        };
      })
    );

    this.syncPromptState();
  }


  // Convert tool names into readable titles

  formatToolName(tool?: string): string {

    if (!tool) {
      return 'Requested operation';
    }

    const name = tool.replace(/_/g, ' ');

    return name.charAt(0).toUpperCase() + name.slice(1);
  }


  // Handle HTTP errors

  private handleHttpError(err: HttpErrorResponse): void {

    if (err.status === 401) {
      return;
    }

    const detail = err.error?.detail;

    const message =
      err.status === 0
        ? 'Cannot reach server. Is the backend running?'
        : typeof detail === 'string'
          ? detail
          : 'Something went wrong. Please try again later.';

    this.addMessage({
      from: 'agent',
      text: message,
      error: true,
    });

    this.notify.error(message);
  }


  // Enable or disable chat input

  private setLoading(value: boolean): void {

    this.loading.set(value);
    this.syncPromptState();
  }

  private syncPromptState(): void {

    if (this.inputBlocked()) {
      this.prompt.disable({ emitEvent: false });
    } else {
      this.prompt.enable({ emitEvent: false });
    }
  }


  // Enter = send, Shift + Enter = new line

  onKeydown(event: KeyboardEvent): void {

    if (
      event.key === 'Enter' &&
      !event.shiftKey &&
      !event.isComposing
    ) {
      event.preventDefault();
      this.send();
    }
  }


  // Add message and scroll to bottom

  private addMessage(
    message: Omit<ChatMessage, 'id'>
  ): void {

    this.messages.update(messages => [
      ...messages,
      {
        ...message,
        id: ++this.messageId,
      },
    ]);

    setTimeout(() => {

      const element =
        this.messagesBox()?.nativeElement;

      if (element) {
        element.scrollTop = element.scrollHeight;
      }

    }, 0);
  }
}
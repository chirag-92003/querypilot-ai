import { Component, ElementRef, inject, signal, viewChild } from '@angular/core';
import { FormControl, ReactiveFormsModule, Validators } from '@angular/forms';

import { JsonPipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Chat as ChatService, AgentStep } from '../../core/chat';
import { Auth } from '../../core/auth';
import { Notify } from '../../core/notify';
import { Navbar } from '../../shared/navbar/navbar';

interface ChatMessage {
  from: 'user' | 'agent';
  text: string;
  steps?: AgentStep[];   // only tool_call / tool_result
  error?: boolean;
}

@Component({
  selector: 'app-chat',
  imports: [ReactiveFormsModule, JsonPipe, Navbar],
  templateUrl: './chat.html',
  styleUrl: './chat.css',
})
export class Chat {
  private readonly chatService = inject(ChatService);
  private readonly auth = inject(Auth);
  private readonly notify = inject(Notify);

  private readonly messagesBox = viewChild<ElementRef<HTMLDivElement>>('messagesBox');

  readonly messages = signal<ChatMessage[]>([]);
  readonly loading = signal(false);
  readonly role = this.auth.getRole();

  readonly prompt = new FormControl('', {
    nonNullable: true,
    validators: [Validators.required],
  });

  send(): void {
    
    const text = this.prompt.value.trim();
    if (!text || this.loading()) return;

    this.addMessage({ from: 'user', text });
    this.prompt.reset();
    this.loading.set(true);

    this.chatService.send(text).subscribe({
      next: res => {
        this.loading.set(false);
        this.addMessage({
          from: 'agent',
          text: res.response ?? 'No answer returned.',
          steps: res.steps.filter(s => s.type !== 'message'),
        });
      },
      error: (err: HttpErrorResponse) => {
        this.loading.set(false);
        if (err.status === 401) return; // interceptor already logged out + notified

        const detail = err.error?.detail;
        const msg = err.status === 0
          ? 'Cannot reach server. Is the backend running?'
          : typeof detail === 'string' ? detail : 'Something went wrong';

        this.addMessage({ from: 'agent', text: msg, error: true });
        this.notify.error(msg);
      },
    });
  }

  // Enter = send, Shift+Enter = new line
  onKeydown(event: KeyboardEvent): void {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.send();
    }
  }

  

  private addMessage(msg: ChatMessage): void {
    this.messages.update(list => [...list, msg]);
    // wait for Angular to render the new message, then scroll down
    setTimeout(() => {
      const el = this.messagesBox()?.nativeElement;
      if (el) el.scrollTop = el.scrollHeight;
    });
  }
}
import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { API_URL } from './api.config';

export type ApprovalDecision = 'approve' | 'reject';

export type ChatStatus =
  | 'completed'
  | 'approval_required'
  | 'error';

export interface AgentStep {
  step: string;
  type: 'tool_call' | 'tool_result' | 'message' | 'approval_required';
  tool?: string;
  args?: Record<string, unknown>;
  content?: string;
  query?: string;
  interrupt_id?: string;
}

export interface ChatResponse {
  status: ChatStatus;
  steps: AgentStep[];
  response: string | null;
  interrupt_id?: string | null;
  error?: string | null;
}

export interface ApprovalRequest {
  interrupt_id: string;
  decision: ApprovalDecision;
}

@Injectable({
  providedIn: 'root',
})
export class Chat {
  private readonly http = inject(HttpClient);

  send(prompt: string): Observable<ChatResponse> {
    return this.http.post<ChatResponse>(
      `${API_URL}/chat/message`,
      { prompt }
    );
  }

  resume(
    interruptId: string,
    decision: ApprovalDecision
  ): Observable<ChatResponse> {

    const body: ApprovalRequest = {
      interrupt_id: interruptId,
      decision,
    };

    return this.http.post<ChatResponse>(
      `${API_URL}/chat/approval`,
      body
    );
  }
}
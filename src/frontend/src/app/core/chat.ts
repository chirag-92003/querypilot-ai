import { Service, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { API_URL } from './api.config';

export interface AgentStep {
  step: string;                                   // 'model' | 'tools'
  type: 'tool_call' | 'tool_result' | 'message';
  tool?: string;                                  // only for tool_call
  args?: Record<string, unknown>;                 // only for tool_call
  content?: string;                               // tool_result / message
}

export interface ChatResponse {
  steps: AgentStep[];
  response: string | null;
}

@Service()
export class Chat {
  private readonly http = inject(HttpClient);

  // Token is added by the interceptor (step 4) — not here
  send(prompt: string): Observable<ChatResponse> {
    return this.http.post<ChatResponse>(`${API_URL}/sql/chat`, { prompt });
  }
}

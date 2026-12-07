import { Service, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable, tap } from 'rxjs';
import { API_URL } from './api.config';

export interface RegisterRequest {
  name: string;
  email: string;
  password: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface UserResponse {
  id: number;
  name: string;
  email: string;
  access_role: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface TokenPayload {
  sub: string;   // user id (string, because create_token uses str(user_id))
  role: string;  // 'admin' | 'manager' | 'employee'
  exp: number;   // expiry, in seconds since 1970
}

@Service()
export class Auth {
  private readonly http = inject(HttpClient);
  private readonly TOKEN_KEY = 'token';

  // /register expects a Pydantic model → JSON body
  register(data: RegisterRequest): Observable<UserResponse> {
    return this.http.post<UserResponse>(`${API_URL}/register`, data);
  }

  // /login uses OAuth2PasswordRequestForm → form-encoded body
  login(creds: LoginRequest): Observable<LoginResponse> {
    const body = new HttpParams()
      .set('username', creds.email)
      .set('password', creds.password);

    return this.http
      .post<LoginResponse>(`${API_URL}/login`, body)
      .pipe(tap(res => localStorage.setItem(this.TOKEN_KEY, res.access_token)));
  }

  logout(): void {
    localStorage.removeItem(this.TOKEN_KEY);
  }

  getToken(): string | null {
    return localStorage.getItem(this.TOKEN_KEY);
  }
  // Logged in = token exists AND not expired
  isLoggedIn(): boolean {
    const payload = this.getPayload();
    if (!payload) return false;

    const expired = payload.exp * 1000 <= Date.now(); // exp is seconds, Date.now() is ms
    if (expired) {
      this.logout(); // clear the stale token
      return false;
    }
    return true;
  }

  getRole(): string | null {
    return this.isLoggedIn() ? this.getPayload()!.role : null;
  }

  getUserId(): number | null {
    return this.isLoggedIn() ? Number(this.getPayload()!.sub) : null;
  }

  // Decodes the JWT payload (no signature check; the backend does that)
  getPayload(): TokenPayload | null {
    const token = this.getToken();
    if (!token) return null;

    try {
      const part = token.split('.')[1];
      let base64 = part.replace(/-/g, '+').replace(/_/g, '/');
      base64 += '='.repeat((4 - (base64.length % 4)) % 4);
      return JSON.parse(atob(base64)) as TokenPayload;
    } catch {
      return null;
    }
  }
}
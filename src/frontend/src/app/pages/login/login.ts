import { Component, inject, signal } from '@angular/core';
import { ReactiveFormsModule, FormBuilder, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { HttpErrorResponse } from '@angular/common/http';
import { Auth } from '../../core/auth';
import { timeout } from 'rxjs/internal/operators/timeout';
import { homeFor } from '../../core/auth-guard';

@Component({
  selector: 'app-login',
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './login.html',
  styleUrl: './login.css',
})
export class Login {
  private readonly fb = inject(FormBuilder);
  private readonly auth = inject(Auth);
  private readonly router = inject(Router);

  readonly error = signal('');
  readonly loading = signal(false);

  readonly form = this.fb.nonNullable.group({
    email: ['', [Validators.required, Validators.email]],
    password: ['', Validators.required],
  });

  constructor() {
    // Already logged in with a valid token → skip the login page
    if (this.auth.isLoggedIn()) {
      this.redirectByRole();
    }
  }

  onSubmit(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    this.error.set('');
    this.loading.set(true);

    this.auth.login(this.form.getRawValue()).subscribe({
      next: () => {
        this.loading.set(false);
        this.redirectByRole();
      },
      error: (err: HttpErrorResponse) => {
        this.loading.set(false);
        this.error.set(this.toMessage(err));
      },
    });
  }


  private redirectByRole(): void {
    this.router.navigate([homeFor(this.auth.getRole())]);
  }

  private toMessage(err: HttpErrorResponse): string {
    if (err.status === 0) return 'Cannot reach server. Is the backend running?';
    const detail = err.error?.detail;
    return typeof detail === 'string' ? detail : 'Login failed';
  }
}
import { Component, inject, signal } from '@angular/core';
import { ReactiveFormsModule, FormBuilder, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { HttpErrorResponse } from '@angular/common/http';
import { switchMap } from 'rxjs';
import { Auth } from '../../core/auth';
import { homeFor } from '../../core/auth-guard';

@Component({
  selector: 'app-register',
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './register.html',
  styleUrl: './register.css',
})
export class Register {
  private readonly fb = inject(FormBuilder);
  private readonly auth = inject(Auth);
  private readonly router = inject(Router);

  readonly error = signal('');
  readonly loading = signal(false);

  readonly form = this.fb.nonNullable.group({
    name: ['', Validators.required],
    email: ['', [Validators.required, Validators.email]],
    password: ['', [Validators.required, Validators.minLength(6)]],
  });

  constructor() {
    // Already logged in → no need to register
    if (this.auth.isLoggedIn()) {
      this.router.navigate([homeFor(this.auth.getRole())]);
    }
  }

  onSubmit(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    this.error.set('');
    this.loading.set(true);

    const data = this.form.getRawValue(); // { name, email, password }

    // Register (JSON) → then log in (form data) with the same credentials
    this.auth.register(data)
      .pipe(switchMap(() => this.auth.login({ email: data.email, password: data.password })))
      .subscribe({
        next: () => {
          this.loading.set(false);
          this.router.navigate(['/chat']);
        },
        error: (err: HttpErrorResponse) => {
          this.loading.set(false);
          this.error.set(this.toMessage(err));
        },
      });
  }

  private toMessage(err: HttpErrorResponse): string {
    if (err.status === 0) return 'Cannot reach server. Is the backend running?';

    const detail = err.error?.detail;
    if (typeof detail === 'string') return detail;          // e.g. "Email already registered"
    if (Array.isArray(detail) && detail.length) {           // 422 from Pydantic validation
      return detail[0].msg ?? 'Invalid input';
    }
    return 'Registration failed';
  }
}
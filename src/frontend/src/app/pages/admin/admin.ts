import { Component, inject, signal } from '@angular/core';

import { HttpErrorResponse } from '@angular/common/http';
import { Admin as AdminService, AdminUserRow, AccessRole } from '../../core/admin';
import { Auth } from '../../core/auth';
import { Notify } from '../../core/notify';
import { Navbar } from '../../shared/navbar/navbar';

@Component({
  selector: 'app-admin',
  imports: [Navbar],
  templateUrl: './admin.html',
  styleUrl: './admin.css',
})
export class Admin {
  private readonly adminService = inject(AdminService);
  private readonly auth = inject(Auth);

  private readonly notify = inject(Notify);

  readonly users = signal<AdminUserRow[]>([]);
  readonly loading = signal(true);
  readonly savingId = signal<number | null>(null);
  readonly myId = this.auth.getUserId();
  readonly roles: AccessRole[] = ['employee', 'manager', 'admin'];

  constructor() {
    this.load();
  }

  load(): void {
    this.loading.set(true);
    this.adminService.listUsers().subscribe({
      next: rows => {
        this.users.set(rows);
        this.loading.set(false);
      },
      error: (err: HttpErrorResponse) => {
        this.loading.set(false);
        this.handleError(err, 'Could not load users');
      },
    });
  }

  saveRole(u: AdminUserRow, value: string): void {
    const role = value as AccessRole;
    if (role === u.access_role) {
      this.notify.info('No change to save');
      return;
    }

    this.savingId.set(u.id);
    this.adminService.updateRole(u.id, role).subscribe({
      next: updated => {
        this.savingId.set(null);
        this.patchRow(u.id, { access_role: updated.access_role as AccessRole });
        this.notify.success(`${u.name} is now ${updated.access_role}`);
      },
      error: (err: HttpErrorResponse) => {
        this.savingId.set(null);
        this.handleError(err, 'Could not update role');
        this.load(); // reset the dropdown to the real value
      },
    });
  }

  saveJobRole(u: AdminUserRow, value: string): void {
    const jobRole = value.trim();
    if (u.employee_id === null) return;
    if (!jobRole) {
      this.notify.error('Job role cannot be empty');
      return;
    }
    if (jobRole === u.job_role) {
      this.notify.info('No change to save');
      return;
    }

    this.savingId.set(u.id);
    this.adminService.updateJobRole(u.employee_id, jobRole).subscribe({
      next: res => {
        this.savingId.set(null);
        this.patchRow(u.id, { job_role: res.job_role });
        this.notify.success(`${u.name}'s job role updated`);
      },
      error: (err: HttpErrorResponse) => {
        this.savingId.set(null);
        this.handleError(err, 'Could not update job role');
      },
    });
  }

  private patchRow(userId: number, changes: Partial<AdminUserRow>): void {
    this.users.update(list =>
      list.map(x => (x.id === userId ? { ...x, ...changes } : x))
    );
  }

  private handleError(err: HttpErrorResponse, fallback: string): void {
    if (err.status === 401) return; // interceptor already handled it
    if (err.status === 0) {
      this.notify.error('Cannot reach server. Is the backend running?');
      return;
    }
    const detail = err.error?.detail;
    if (typeof detail === 'string') this.notify.error(detail);
    else if (Array.isArray(detail) && detail.length) this.notify.error(detail[0].msg ?? fallback);
    else this.notify.error(fallback);
  }
}
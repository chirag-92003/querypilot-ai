import { Service, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { API_URL } from './api.config';
import { UserResponse } from './auth';

export type AccessRole = 'employee' | 'manager' | 'admin';

export interface AdminUserRow {
  id: number;
  name: string;
  email: string;
  access_role: AccessRole;
  employee_id: number | null;
  job_role: string | null;
}

export interface JobRoleResponse {
  message: string;
  job_role: string;
}

@Service()
export class Admin {
  private readonly http = inject(HttpClient);

  listUsers(): Observable<AdminUserRow[]> {
    return this.http.get<AdminUserRow[]>(`${API_URL}/admin/users`);
  }

  updateRole(userId: number, accessRole: AccessRole): Observable<UserResponse> {
    return this.http.patch<UserResponse>(
      `${API_URL}/admin/users/${userId}/role`,
      { access_role: accessRole }
    );
  }

  updateJobRole(empId: number, jobRole: string): Observable<JobRoleResponse> {
    return this.http.patch<JobRoleResponse>(
      `${API_URL}/admin/emp/${empId}/jobrole`,
      { job_role: jobRole }
    );
  }
}
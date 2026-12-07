import { Routes } from '@angular/router';
import { Login } from './pages/login/login';
import { Register } from './pages/register/register';
import { Chat } from './pages/chat/chat';
import { Admin } from './pages/admin/admin';
import { roleGuard } from './core/auth-guard';

export const routes: Routes = [
  { path: '', redirectTo: 'login', pathMatch: 'full' },
  { path: 'login', component: Login },
  { path: 'register', component: Register },
  { path: 'chat', component: Chat, canActivate: [roleGuard('employee', 'manager')] },
  { path: 'admin', component: Admin, canActivate: [roleGuard('admin')] },
  { path: '**', redirectTo: 'login' },
];
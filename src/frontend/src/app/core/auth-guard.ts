import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { Auth } from './auth';
import { Notify } from './notify';

export const homeFor = (role: string | null): string =>
  role === 'admin' ? '/admin' : '/chat';

export const roleGuard = (...allowedRoles: string[]): CanActivateFn => {
  return () => {
    const auth = inject(Auth);
    const router = inject(Router);
    const notify = inject(Notify);

    if (!auth.isLoggedIn()) {
      notify.error('Please log in first');
      return router.createUrlTree(['/login']);
    }

    const role = auth.getRole();
    if (role !== null && allowedRoles.includes(role)) return true;

    notify.error("You don't have permission to access that page");
    return router.createUrlTree([homeFor(role)]);
  };
};
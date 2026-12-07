import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';
import { Auth } from './auth';
import { API_URL } from './api.config';
import { Notify } from './notify';

// Endpoints that must NOT get a token or trigger auto-logout
const PUBLIC_URLS = [`${API_URL}/login`, `${API_URL}/register`];

export const authInterceptor: HttpInterceptorFn = (req, next) => {
    const auth = inject(Auth);
    const router = inject(Router);
    const notify = inject(Notify);

    const isOurApi = req.url.startsWith(API_URL);
    const isPublic = PUBLIC_URLS.includes(req.url);
    const token = auth.getToken();

    // Requests are immutable → clone with the extra header
    const authReq =
        token && isOurApi && !isPublic
            ? req.clone({ setHeaders: { Authorization: `Bearer ${token}` } })
            : req;

    return next(authReq).pipe(
        catchError((err: HttpErrorResponse) => {
            // 401 on a protected call = token missing/expired/invalid → log out
            if (err.status === 401 && isOurApi && !isPublic) {
                auth.logout();
                notify.error('Your session has expired. Please log in again.');
                router.navigate(['/login']);
            }
            return throwError(() => err); // still pass the error to the component
        })
    );
};
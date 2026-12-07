import { Component, inject, input } from '@angular/core';
import { Router } from '@angular/router';
import { Auth } from '../../core/auth';
import { Notify } from '../../core/notify';

@Component({
  selector: 'app-navbar',
  imports: [],
  templateUrl: './navbar.html',
  styleUrl: './navbar.css',
})
export class Navbar {
  private readonly auth = inject(Auth);
  private readonly router = inject(Router);
  private readonly notify = inject(Notify);

  readonly title = input.required<string>();
  readonly role = this.auth.getRole();

  logout(): void {
    this.auth.logout();
    this.notify.info('Logged out');
    this.router.navigate(['/login']);
  }
}
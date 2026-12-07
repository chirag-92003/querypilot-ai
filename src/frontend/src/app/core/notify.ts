import { Service, inject } from '@angular/core';
import { MatSnackBar } from '@angular/material/snack-bar';

@Service()
export class Notify {
  private readonly snackBar = inject(MatSnackBar);

  error(message: string): void {
    this.open(message, 'snack-error');
  }

  success(message: string): void {
    this.open(message, 'snack-success');
  }

  info(message: string): void {
    this.open(message, 'snack-info');
  }

  private open(message: string, panelClass: string): void {
    this.snackBar.open(message, 'Close', {
      duration: 3000,
      horizontalPosition: 'right',
      verticalPosition: 'top',
      panelClass: [panelClass],
    });
  }
}
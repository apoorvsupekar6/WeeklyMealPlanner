import { Component, signal } from '@angular/core';
import { RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet],
  template: `
  <div class="layout">
    <header class="site-header"><h1>Meal Planner</h1></header>
    <main>
  <router-outlet></router-outlet>
    </main>
    <footer class="site-footer">&copy; 2025 Meal Planner</footer>
  </div>
  `,
  styles: [`
    .layout { min-height:100vh; display:flex; flex-direction:column; font-family:Arial, sans-serif; }
    .site-header { background:#24292e; color:#fff; padding:.75rem 1rem; }
    main { flex:1; padding:1rem; background:#f5f7fa; }
    .site-footer { text-align:center; font-size:.8rem; color:#555; padding:.75rem 0; }
  `]
})
export class App {
  protected readonly title = signal('meal-planner-ui');
}

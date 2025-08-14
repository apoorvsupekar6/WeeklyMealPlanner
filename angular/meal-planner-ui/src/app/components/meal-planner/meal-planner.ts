import { Component, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MealPlanService, PlanResponse } from '../../services/meal-plan';

@Component({
  selector: 'app-meal-planner',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
  <div class="container">
    <h1>Meal Planner</h1>
    <form (ngSubmit)="submit()" #f="ngForm" class="form">
      <label>Prompt
        <textarea [(ngModel)]="prompt" name="prompt" rows="3" required placeholder="Give me 3 vegetarian dinners under $20"></textarea>
      </label>
      <div class="row">
        <label>Meals <input type="number" [(ngModel)]="meals" name="meals" min="1"/></label>
        <label>Budget $ <input type="number" step="0.01" [(ngModel)]="budget" name="budget"/></label>
        <label>Max Calories <input type="number" [(ngModel)]="maxCalories" name="maxCalories"/></label>
      </div>
  <label>Pantry Items (comma separated)
        <input type="text" [(ngModel)]="pantryInput" name="pantry" placeholder="pasta,rice,tomato" />
      </label>
      <button type="submit" [disabled]="loading()">Plan</button>
    </form>

    <div *ngIf="error()" class="error">{{error()}}</div>
    <div *ngIf="loading()">Loading...</div>

    <div *ngIf="plan() as p" class="results">
      <h2>Meals</h2>
      <div *ngIf="!p.plan.meals?.length">No meals (may have been filtered by calories)</div>
      <div class="meal" *ngFor="let m of p.plan.meals">
  <h3>{{m.title}} <small *ngIf="m.estimated_cost">(&dollar;{{m.estimated_cost}})</small></h3>
        <ul>
          <li *ngFor="let ing of m.ingredients">{{ing.name}} <span *ngIf="ing.quantity"> - {{ing.quantity}} {{ing.unit||''}}</span></li>
        </ul>
      </div>
      <h2>Grocery List</h2>
      <table *ngIf="p.plan.grocery_list?.length">
        <thead><tr><th>Item</th><th>Qty</th><th>Cost</th><th>Pantry</th></tr></thead>
        <tbody>
          <tr *ngFor="let gi of p.plan.grocery_list">
            <td>{{gi.ingredient.name}}</td>
            <td>{{gi.total_quantity || ''}} {{gi.unit||''}}</td>
            <td>&dollar;{{gi.estimated_cost || 0}}</td>
            <td>{{gi.in_pantry ? '✔' : ''}}</td>
          </tr>
        </tbody>
      </table>
      <div *ngIf="p.plan.substitutions?.length">
        <h2>Substitutions</h2>
        <ul>
          <li *ngFor="let s of p.plan.substitutions">Replace {{s.original}} with {{s.alternative}} (save &dollar;{{s.estimated_savings}})</li>
        </ul>
      </div>
  <p><strong>Total:</strong> &dollar;{{p.plan.total_estimated_cost}}</p>
      <p *ngIf="p.plan.notes" class="note">{{p.plan.notes}}</p>
    </div>
  </div>
  `,
  styles: `
  .container { max-width: 900px; margin: 1rem auto; font-family: Arial, sans-serif; }
  textarea, input { width: 100%; box-sizing: border-box; margin-top: .25rem; }
  form.form { display: flex; flex-direction: column; gap: 1rem; background:#f7f7f7; padding:1rem; border-radius:8px; }
  .row { display:flex; gap:1rem; }
  .row label { flex:1; }
  button { padding:.6rem 1.2rem; cursor:pointer; }
  table { border-collapse: collapse; width:100%; }
  th, td { border:1px solid #ccc; padding:.4rem .6rem; }
  h3 { margin-bottom:.3rem; }
  .meal { border:1px solid #ddd; padding:.5rem .8rem; border-radius:6px; margin-bottom:.75rem; background:#fff; }
  .error { color:#b00020; }
  .note { background:#fff3cd; padding:.5rem; border-radius:4px; }
  `
})
export class MealPlannerComponent {
  prompt = '';
  meals: number | null = 3;
  budget: number | null = null;
  maxCalories: number | null = null;
  pantryInput = '';
  loading = signal(false);
  error = signal<string | null>(null);
  plan = signal<PlanResponse | null>(null);

  constructor(private svc: MealPlanService) {}

  async submit() {
    this.error.set(null);
    this.loading.set(true);
    this.plan.set(null);
    try {
      const pantry = this.pantryInput ? this.pantryInput.split(',').map(x=>x.trim()).filter(Boolean) : undefined;
      const resp = await this.svc.generate({
        prompt: this.prompt,
        meals: this.meals || undefined,
        budget: this.budget || undefined,
        max_calories: this.maxCalories || undefined,
        pantry
      });
      this.plan.set(resp);
    } catch (e:any) {
      this.error.set(e.message || 'Request failed');
    } finally {
      this.loading.set(false);
    }
  }
}

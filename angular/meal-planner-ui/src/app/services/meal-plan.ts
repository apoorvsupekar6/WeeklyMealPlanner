import { Injectable } from '@angular/core';
import axios, { AxiosInstance } from 'axios';

export interface PlanRequest {
  prompt: string;
  meals?: number;
  budget?: number;
  max_calories?: number;
  pantry?: string[] | Record<string, any>;
}

export interface Ingredient {
  name: string;
  quantity?: number;
  unit?: string;
  category?: string;
}

export interface Recipe {
  title: string;
  ingredients: Ingredient[];
  instructions: string[];
  estimated_cost?: number;
  calories_per_serving?: number;
  servings: number;
  tags: string[];
}

export interface GroceryItem {
  ingredient: Ingredient;
  total_quantity?: number;
  unit?: string;
  estimated_cost?: number;
  in_pantry?: boolean;
  need_to_buy_quantity?: number;
}

export interface SubstitutionSuggestion {
  original: string; alternative: string; estimated_savings: number; reason?: string;
}

export interface MealPlan {
  meals: Recipe[];
  total_estimated_cost?: number;
  total_calories?: number;
  grocery_list: GroceryItem[];
  notes?: string;
  substitutions: SubstitutionSuggestion[];
}

export interface PlanResponse { plan: MealPlan; }

@Injectable({ providedIn: 'root' })
export class MealPlanService {
  private http: AxiosInstance;
  constructor() {
  // Determine API base URL with the following precedence:
  // 1. window.MEALPLAN_API_BASE (set in index.html or elsewhere before Angular bootstraps)
  // 2. <meta name="mealplan-api-base" content="..."> tag
  // 3. If running on Angular dev server port 4200 -> use '' (proxy config handles /plan)
  // 4. Fallback to http://localhost:8000
  const win = window as any;
  const metaTag = document.querySelector('meta[name="mealplan-api-base"]');
  const inferred = (location.port === '4200') ? '' : 'http://localhost:8000';
  const base = win.MEALPLAN_API_BASE || metaTag?.getAttribute('content') || inferred;
  this.http = axios.create({ baseURL: base });
  }

  async generate(req: PlanRequest): Promise<PlanResponse> {
    try {
      const resp = await this.http.post<PlanResponse>('/plan', req);
      return resp.data;
    } catch (err: any) {
      // If proxy failed (404 from Angular dev server) and we were using '' baseURL, retry direct backend
      const status = err?.response?.status;
      const wasProxyMode = (this.http.defaults.baseURL === '');
      if (status === 404 && wasProxyMode) {
        const direct = axios.create({ baseURL: 'http://localhost:8000' });
        const resp2 = await direct.post<PlanResponse>('/plan', req);
        return resp2.data;
      }
      throw err;
    }
  }
}

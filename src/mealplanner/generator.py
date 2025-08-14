from __future__ import annotations
from typing import Optional
from .providers import LLMProvider, MockProvider
from .models import MealPlan, UserPantry
from .costs import estimate_recipe_cost, aggregate_grocery_list, total_cost, suggest_substitutions

class MealPlanGenerator:
    def __init__(self, provider: Optional[LLMProvider] = None):
        self.provider = provider or MockProvider()

    def plan(self, user_prompt: str, n: int = 3, budget: Optional[float] = None, max_calories: Optional[int] = None, pantry: Optional[UserPantry] = None) -> MealPlan:
        recipes = self.provider.generate_recipes(user_prompt, n=n)
        # cost each
        for r in recipes:
            if r.estimated_cost is None:
                r.estimated_cost = estimate_recipe_cost(r)
        # calorie filter (simple, drop over max)
        if max_calories is not None:
            recipes = [r for r in recipes if (r.calories_per_serving or max_calories) <= max_calories]
        gl = aggregate_grocery_list(recipes, pantry=pantry)  # type: ignore
        tc = total_cost(recipes)
        total_calories = sum(r.calories_per_serving or 0 for r in recipes)
        notes = None
        if budget is not None and tc > budget:
            notes = f"Estimated cost ${tc} exceeds budget ${budget}. Consider simpler recipes or substitutions."
        subs = suggest_substitutions(gl, current_total=tc, budget=budget)
        return MealPlan(meals=recipes, total_estimated_cost=tc, total_calories=total_calories, grocery_list=gl, notes=notes, substitutions=subs)

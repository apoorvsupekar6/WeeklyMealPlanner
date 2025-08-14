from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List, Optional, Dict

class Ingredient(BaseModel):
    name: str
    quantity: Optional[float] = None
    unit: Optional[str] = None
    category: Optional[str] = None  # e.g., produce, dairy, pantry

class GroceryItem(BaseModel):
    ingredient: Ingredient
    total_quantity: Optional[float] = None
    unit: Optional[str] = None
    estimated_cost: Optional[float] = None
    in_pantry: bool = False
    need_to_buy_quantity: Optional[float] = None

class Recipe(BaseModel):
    title: str
    ingredients: List[Ingredient]
    instructions: List[str]
    estimated_cost: Optional[float] = None
    calories_per_serving: Optional[int] = None
    servings: int = 1
    tags: List[str] = Field(default_factory=list)

class SubstitutionSuggestion(BaseModel):
    original: str
    alternative: str
    estimated_savings: float
    reason: Optional[str] = None

class MealPlan(BaseModel):
    meals: List[Recipe]
    total_estimated_cost: Optional[float] = None
    total_calories: Optional[int] = None
    grocery_list: List[GroceryItem] = Field(default_factory=list)
    notes: Optional[str] = None
    substitutions: List[SubstitutionSuggestion] = Field(default_factory=list)

class UserPantry(BaseModel):
    items: Dict[str, Ingredient] = Field(default_factory=dict)

    def has(self, name: str) -> bool:
        return name.lower() in (k.lower() for k in self.items.keys())

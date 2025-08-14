from __future__ import annotations
from typing import Dict, List, Tuple
from .models import Recipe, GroceryItem, Ingredient, UserPantry, SubstitutionSuggestion

DEFAULT_PRICE_MAP: Dict[str, float] = {
    "pasta": 1.5,
    "tomato": 0.7,
    "olive oil": 0.1,  # per tbsp
    "onion": 0.5,
    "garlic": 0.1,
    "rice": 0.02,  # per 10g
    "beans": 1.2,
}

CATEGORY_ORDER = ["produce","meat","dairy","bakery","pantry","frozen","other"]

def estimate_recipe_cost(recipe: Recipe, price_map: Dict[str,float] = DEFAULT_PRICE_MAP) -> float:
    total = 0.0
    for ing in recipe.ingredients:
        key = ing.name.lower()
        unit_price = price_map.get(key)
        if unit_price is None:
            continue
        qty = ing.quantity or 1
        total += unit_price * qty
    return round(total, 2)

def aggregate_grocery_list(recipes: List[Recipe], price_map: Dict[str,float] = DEFAULT_PRICE_MAP, pantry: UserPantry | None = None) -> List[GroceryItem]:
    acc: Dict[str, GroceryItem] = {}
    for r in recipes:
        for ing in r.ingredients:
            key = ing.name.lower()
            if key not in acc:
                in_pantry = pantry.has(key) if pantry else False
                acc[key] = GroceryItem(ingredient=Ingredient(name=ing.name, category=ing.category), total_quantity=0, unit=ing.unit, estimated_cost=0, in_pantry=in_pantry)
            gi = acc[key]
            if ing.quantity:
                gi.total_quantity = (gi.total_quantity or 0) + ing.quantity
            # cost
            unit_price = price_map.get(key)
            if unit_price and ing.quantity:
                gi.estimated_cost = round((gi.estimated_cost or 0) + unit_price * ing.quantity, 2)
    # adjust need_to_buy based on pantry
    if pantry:
        for gi in acc.values():
            if gi.in_pantry:
                gi.need_to_buy_quantity = 0
            else:
                gi.need_to_buy_quantity = gi.total_quantity
    # sort by category order
    def sort_key(item: GroceryItem):
        cat = item.ingredient.category or 'other'
        order = CATEGORY_ORDER.index(cat) if cat in CATEGORY_ORDER else len(CATEGORY_ORDER)
        return (order, item.ingredient.name)
    return sorted(acc.values(), key=sort_key)

def total_cost(recipes: List[Recipe]) -> float:
    return round(sum(r.estimated_cost or 0 for r in recipes), 2)

SUBSTITUTIONS: Dict[str, Tuple[str, float]] = {
    # original -> (alternative, savings per unit)
    "olive oil": ("canola oil", 0.03),
    "tomato": ("canned tomato", 0.2),
    "pasta": ("rice", 0.1),
}

def suggest_substitutions(grocery_list: List[GroceryItem], price_map: Dict[str,float] = DEFAULT_PRICE_MAP, budget: float | None = None, current_total: float | None = None) -> List[SubstitutionSuggestion]:
    suggestions: List[SubstitutionSuggestion] = []
    if budget is not None and current_total is not None and current_total <= budget:
        return suggestions
    for gi in grocery_list:
        key = gi.ingredient.name.lower()
        if key in SUBSTITUTIONS:
            alt, savings = SUBSTITUTIONS[key]
            qty = gi.total_quantity or 1
            total_savings = round(savings * qty, 2)
            suggestions.append(SubstitutionSuggestion(original=gi.ingredient.name, alternative=alt, estimated_savings=total_savings, reason="Cost reduction"))
    # sort by savings desc
    return sorted(suggestions, key=lambda s: s.estimated_savings, reverse=True)

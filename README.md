# Daily Meal Planner & Grocery Assistant

Prototype prompt-driven application that helps users plan meals, generate recipes, and build optimized grocery lists with budgeting and dietary constraints.

## Features (MVP)
- Prompt-based meal plan & recipe generation (LLM-backed, pluggable provider)
- Dietary & budget constraints parsed from natural language
- Simple pantry inventory file support (JSON list or mapping)
- Grocery list aggregation & categorization (produce, dairy, pantry, etc.)
- Cost estimation with naive price map + dynamic substitution suggestions when over budget
- Calorie filtering (max calories per serving)
- CLI workflow for rapid iteration

## Planned Extensions
- Weekly planning & calendar export
- Nutrition analysis (kcal / macros)
- Store API integration
- Export to delivery services

## Quick Start
1. Create a `.env` file with your LLM API key (e.g. `OPENAI_API_KEY=...`).
2. Install (editable):
```
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e .[llm,cli]
```
3. Run CLI:
```
mealplan "Give me 3 vegetarian dinners under $15 total and a shopping list"
```
Advanced example with calorie filter & pantry file:
```
mealplan "5 budget-friendly dinners under $25" --max-calories 500 --pantry-file pantry.json
```

## CLI Usage
```
mealplan --help
```
Key options:
- `--meals N` number of meals to request.
- `--budget FLOAT` budget threshold; shows substitution suggestions if exceeded.
- `--max-calories INT` filter out recipes exceeding calories per serving.
- `--pantry-file PATH` JSON file of pantry items (either `["pasta","rice"]` or `{ "pasta": {"quantity":1}}`).
- `--json-out` raw JSON output.

## Testing
```
pip install -e .[cli]
pytest
```

## Architecture
- `mealplanner.prompt`: prompt templates & parsing
- `mealplanner.models`: Pydantic models (MealPlan, Recipe, Ingredient, GroceryItem)
- `mealplanner.providers`: LLM provider abstraction
- `mealplanner.generator`: Orchestrates end-to-end planning
- `mealplanner.costs`: Naive cost estimation & substitution engine

---
MIT License

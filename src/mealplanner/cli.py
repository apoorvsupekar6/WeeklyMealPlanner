from __future__ import annotations
import json
import typer
from rich.console import Console
from rich.table import Table
from .generator import MealPlanGenerator
from .models import UserPantry
import json as _json

app = typer.Typer(add_completion=False)
console = Console()

@app.command()
def mealplan(prompt: str = typer.Argument(..., help="Natural language meal planning request."),
            meals: int = typer.Option(3, help="Number of meals to generate."),
            budget: float = typer.Option(None, help="Budget ceiling in dollars."),
            max_calories: int = typer.Option(None, help="Max calories per serving (filters recipes)."),
            pantry_file: str = typer.Option(None, help="Path to pantry JSON (list or {name: {quantity, unit}})."),
            json_out: bool = typer.Option(False, help="Output raw JSON.")):
    """Generate a meal plan & grocery list from a natural language prompt."""
    gen = MealPlanGenerator()
    pantry = None
    if pantry_file:
        try:
            with open(pantry_file, 'r', encoding='utf-8') as f:
                data = _json.load(f)
            if isinstance(data, list):
                items = {str(x).lower(): {"name": x} for x in data}
            else:
                items = {k.lower(): v | {"name": k} for k, v in data.items()}
            from .models import Ingredient
            pantry_items = {k: Ingredient(**v) for k, v in items.items()}
            pantry = UserPantry(items=pantry_items)
        except Exception as e:
            console.print(f"[red]Failed to load pantry file: {e}[/red]")
    plan = gen.plan(prompt, n=meals, budget=budget, max_calories=max_calories, pantry=pantry)
    if json_out:
        console.print(json.dumps(plan.model_dump(), indent=2))
        raise typer.Exit()
    console.rule("Meal Plan")
    for r in plan.meals:
        console.print(f"[bold]{r.title}[/bold] (${r.estimated_cost or 0}) - tags: {', '.join(r.tags)}")
        for ing in r.ingredients:
            qty = f" {ing.quantity}{ing.unit or ''}" if ing.quantity else ""
            console.print(f"  - {ing.name}{qty}")
    if plan.notes:
        console.print(f"[yellow]Note: {plan.notes}[/yellow]")
    table = Table(title="Grocery List")
    table.add_column("Item")
    table.add_column("Qty")
    table.add_column("Est Cost")
    for gi in plan.grocery_list:
        qty = f"{gi.total_quantity or ''} {gi.unit or ''}".strip()
        table.add_row(gi.ingredient.name, qty, f"${gi.estimated_cost or 0:.2f}")
    console.print(table)
    console.print(f"Total Estimated Cost: ${plan.total_estimated_cost}")
    if plan.substitutions:
        console.rule("Substitution Suggestions")
        for s in plan.substitutions:
            console.print(f"Replace [bold]{s.original}[/bold] with [green]{s.alternative}[/green] to save ${s.estimated_savings} - {s.reason or ''}")

if __name__ == "__main__":
    app()

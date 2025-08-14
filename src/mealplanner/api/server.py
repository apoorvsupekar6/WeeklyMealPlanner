from __future__ import annotations
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from ..generator import MealPlanGenerator
from ..models import UserPantry, Ingredient
from ..prompt import parse_prompt

app = FastAPI(title="Meal Planner API", version="0.1.0")

# Allow CORS so the Angular dev server (localhost:4200) can call API even without proxy
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

gen = MealPlanGenerator()

class PlanRequest(BaseModel):
    prompt: str
    meals: int | None = None
    budget: float | None = None
    max_calories: int | None = None
    pantry: dict[str, dict] | list[str] | None = None

class PlanResponse(BaseModel):
    plan: dict

@app.get("/health")
async def health():  # simple liveness probe
    return {"status": "ok"}

@app.post("/plan", response_model=PlanResponse)
async def plan(req: PlanRequest):
    parsed = parse_prompt(req.prompt)
    meals = req.meals or parsed.meals or 3
    budget = req.budget if req.budget is not None else parsed.budget
    max_cal = req.max_calories if req.max_calories is not None else parsed.calories
    pantry = None
    if req.pantry:
        if isinstance(req.pantry, list):
            items = {x.lower(): {"name": x} for x in req.pantry}
        else:
            items = {k.lower(): v | {"name": k} for k, v in req.pantry.items()}
        pantry = UserPantry(items={k: Ingredient(**v) for k, v in items.items()})
    plan = gen.plan(req.prompt, n=meals, budget=budget, max_calories=max_cal, pantry=pantry)
    return PlanResponse(plan=plan.model_dump())


def run():  # entry point
    import uvicorn
    uvicorn.run("mealplanner.api.server:app", host="0.0.0.0", port=8000, reload=True)

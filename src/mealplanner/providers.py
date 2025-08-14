from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List
from .models import Recipe
import os

# Optional dotenv loading for local development; safe no-op if missing
try:  # pragma: no cover - trivial
    import dotenv  # type: ignore
except Exception:  # noqa: E722
    dotenv = None  # type: ignore
if dotenv:
    try:
        dotenv.load_dotenv()  # type: ignore[attr-defined]
    except Exception:
        pass

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover
    OpenAI = None  # type: ignore

class LLMProvider(ABC):
    @abstractmethod
    def generate_recipes(self, prompt: str, n: int = 1) -> List[Recipe]:
        ...

class OpenAIProvider(LLMProvider):
    def __init__(self, model: str = "gpt-4o-mini", api_key: str | None = None, organization: str | None = None):
        """LLM provider using OpenAI-compatible API.

        Parameters:
            model: Model name.
            api_key: Explicit API key; if None, reads OPENAI_API_KEY env.
            organization: Optional organization ID (OPENAI_ORG env fallback).
        """
        if OpenAI is None:
            raise RuntimeError("openai package not installed. Install with [llm] extras.")
        key = api_key or os.getenv("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("OPENAI_API_KEY not set. Add it to environment or .env file.")
        org = organization or os.getenv("OPENAI_ORG")
        # OpenAI() client will pick up env vars; set them explicitly to be safe
        os.environ.setdefault("OPENAI_API_KEY", key)
        if org:
            os.environ.setdefault("OPENAI_ORG", org)
        self.client = OpenAI(api_key=key, organization=org)  # type: ignore[arg-type]
        self.model = model

    def generate_recipes(self, prompt: str, n: int = 1) -> List[Recipe]:
        system = "You are a helpful meal planning assistant who outputs JSON strictly."
        user = f"Generate {n} concise healthy recipes as JSON list with keys: title, ingredients(list of objects name, quantity, unit, category), instructions(list), estimated_cost, calories_per_serving, servings, tags(list). Requirements: {prompt}. Keep quantities numeric where possible."
        resp = self.client.chat.completions.create(model=self.model, messages=[{"role":"system","content":system},{"role":"user","content":user}], temperature=0.7)
        import json
        text = resp.choices[0].message.content
        try:
            data = json.loads(text)
        except Exception:
            # attempt to extract JSON substring
            import re
            match = re.search(r"\[.*\]", text, re.DOTALL)
            if not match:
                raise ValueError("Model did not return JSON list")
            data = json.loads(match.group(0))
        recipes: List[Recipe] = []
        for r in data:
            ingredients = []
            for ing in r.get("ingredients", []):
                ingredients.append({
                    "name": ing.get("name"),
                    "quantity": ing.get("quantity"),
                    "unit": ing.get("unit"),
                    "category": ing.get("category")
                })
            recipes.append(Recipe(
                title=r.get("title","Untitled"),
                ingredients=ingredients,  # type: ignore
                instructions=r.get("instructions", []),
                estimated_cost=r.get("estimated_cost"),
                calories_per_serving=r.get("calories_per_serving"),
                servings=r.get("servings",1),
                tags=r.get("tags",[])
            ))
        return recipes

class MockProvider(LLMProvider):
    def generate_recipes(self, prompt: str, n: int = 1) -> List[Recipe]:
        # deterministic stub for tests
        base = Recipe(
            title="Veggie Pasta",
            ingredients=[
                {"name": "pasta", "quantity": 200, "unit": "g", "category": "pantry"},
                {"name": "tomato", "quantity": 2, "unit": None, "category": "produce"},
                {"name": "olive oil", "quantity": 1, "unit": "tbsp", "category": "pantry"},
            ],  # type: ignore
            instructions=["Boil pasta","Saute tomatoes","Combine"],
            estimated_cost=4.0,
            calories_per_serving=450,
            servings=2,
            tags=["vegetarian","easy"]
        )
        return [base for _ in range(n)]

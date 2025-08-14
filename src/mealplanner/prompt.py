from __future__ import annotations
from dataclasses import dataclass
import re

@dataclass
class ParsedPrompt:
    raw: str
    meals: int | None = None
    budget: float | None = None
    dietary: list[str] | None = None
    calories: int | None = None

BUDGET_RE = re.compile(r"under \$?(\d+(?:\.\d+)?)", re.I)
# allow optional adjectives like 'vegetarian' between number and keyword
MEALS_RE = re.compile(r"(\d+) (?:[a-zA-Z-]+\s+){0,2}?(?:meals|dinners|recipes)", re.I)
CAL_RE = re.compile(r"under (\d{2,4}) calories", re.I)

DIETARY_KEYWORDS = ["vegan","vegetarian","gluten-free","dairy-free","low-carb","keto","paleo"]

def parse_prompt(text: str) -> ParsedPrompt:
    budget = None
    m = BUDGET_RE.search(text)
    if m:
        budget = float(m.group(1))
    meals = None
    m2 = MEALS_RE.search(text)
    if m2:
        meals = int(m2.group(1))
    cal = None
    m3 = CAL_RE.search(text)
    if m3:
        cal = int(m3.group(1))
    diet = [k for k in DIETARY_KEYWORDS if k in text.lower()]
    return ParsedPrompt(raw=text, meals=meals, budget=budget, calories=cal, dietary=diet or None)

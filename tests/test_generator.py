from mealplanner.generator import MealPlanGenerator
from mealplanner.models import UserPantry, Ingredient



def test_mock_provider_generates_meals():
    gen = MealPlanGenerator()
    plan = gen.plan("3 vegetarian dinners", n=3)
    assert len(plan.meals) == 3
    assert plan.total_estimated_cost is not None
    assert plan.grocery_list


def test_calorie_filtering():
    gen = MealPlanGenerator()
    # mock recipes have 450 calories so filtering below that should drop them
    plan = gen.plan("3 dinners", n=3, max_calories=400)
    assert len(plan.meals) == 0


def test_pantry_marks_items():
    gen = MealPlanGenerator()
    pantry = UserPantry(items={"pasta": Ingredient(name="pasta")})
    plan = gen.plan("2 dinners", n=2, pantry=pantry)
    pasta_items = [gi for gi in plan.grocery_list if gi.ingredient.name.lower()=="pasta"]
    assert pasta_items and pasta_items[0].in_pantry


def test_substitution_suggestions():
    gen = MealPlanGenerator()
    plan = gen.plan("3 dinners", n=3, budget=1)  # force over budget
    assert plan.substitutions  # should have at least one

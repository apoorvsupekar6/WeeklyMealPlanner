from mealplanner.prompt import parse_prompt


def test_parse_prompt_basic():
    p = parse_prompt("Give me 5 vegetarian dinners under $40 under 500 calories")
    assert p.meals == 5
    assert p.budget == 40
    assert p.calories == 500
    assert 'vegetarian' in p.dietary

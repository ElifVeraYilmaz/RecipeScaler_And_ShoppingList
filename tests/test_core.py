from app.models import Ingredient, Recipe
from app.services import build_shopping_list, search_recipes_by_ingredient
from app.unit_converter import format_amount


def test_ingredient_scaling_and_merging():
    flour = Ingredient("Un", 300, "g")
    scaled = flour * 2
    assert scaled.amount == 600
    assert scaled.unit == "g"

    merged = scaled + Ingredient("un", 400, "g")
    assert merged.amount == 1000
    assert merged.unit == "g"


def test_format_amount_metric_rollover():
    assert format_amount(1500, "g") == (1.5, "kg")
    assert format_amount(1000, "ml") == (1.0, "l")


def test_search_and_shopping_list():
    recipes = [
        Recipe(
            id="r1",
            name="Krep",
            name_en="Crepes",
            servings=4,
            ingredients=[Ingredient("Süt", 500, "ml")],
        ),
        Recipe(
            id="r2",
            name="Sütlaç",
            name_en="Rice Pudding",
            servings=4,
            ingredients=[Ingredient("Süt", 500, "ml")],
        ),
    ]
    found = search_recipes_by_ingredient(recipes, "süt")
    assert len(found) == 2

    shopping = build_shopping_list(
        [{"recipe_id": "r1", "servings": 4}, {"recipe_id": "r2", "servings": 4}],
        recipes=recipes,
    )
    assert shopping == [{"name": "Süt", "amount": 1.0, "unit": "l"}]

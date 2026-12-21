import pytest

from app.exceptions import IncompatibleUnitError, InvalidServingsError, RecipeNotFoundError
from app.models import Ingredient, Recipe
from app.services import (
    build_shopping_list,
    build_shopping_list_grouped,
    find_recipe_by_id,
    search_recipes_by_ingredient,
)
from app.unit_converter import format_amount, format_kitchen_hint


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
        lang="tr",
    )
    assert shopping == [
        {
            "name": "Süt",
            "amount": 1.0,
            "unit": "l",
            "kitchen_hint": "≈ 5 su bardağı",
        }
    ]


def test_shopping_list_grouped_by_recipe():
    recipes = [
        Recipe(
            id="r1",
            name="Pankek",
            name_en="Pancakes",
            servings=2,
            ingredients=[Ingredient("Un", 200, "g")],
        ),
        Recipe(
            id="r2",
            name="Sütlaç",
            name_en="Rice Pudding",
            servings=4,
            ingredients=[Ingredient("Süt", 500, "ml")],
        ),
    ]
    grouped = build_shopping_list_grouped(
        [{"recipe_id": "r1", "servings": 2}, {"recipe_id": "r2", "servings": 4}],
        recipes=recipes,
        lang="tr",
    )
    assert [g["recipe_name"] for g in grouped] == ["Pankek", "Sütlaç"]
    assert grouped[0]["items"][0]["name"] == "Un"


def test_incompatible_unit_raises():
    with pytest.raises(IncompatibleUnitError):
        _ = Ingredient("Süt", 200, "ml") + Ingredient("Süt", 100, "g")


def test_invalid_servings_and_missing_recipe():
    recipe = Recipe(id="r1", name="Krep", name_en="Crepes", servings=4, ingredients=[])
    with pytest.raises(InvalidServingsError):
        recipe.scale(0)

    with pytest.raises(RecipeNotFoundError):
        find_recipe_by_id([recipe], "yok")


def test_kitchen_hint_cup_plus_tbsp():
    hint_tr = format_kitchen_hint("Un", 400.0, "g", lang="tr")
    assert hint_tr is not None
    assert "su bardağı" in hint_tr
    assert "yemek kaşığı" in hint_tr

    assert format_kitchen_hint("Yumurta", 1.5, "adet", lang="tr") is None

def test_shopping_list_en_consolidation():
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
            ingredients=[Ingredient("Milk", 500, "ml")],
        ),
    ]
    shopping = build_shopping_list(
        [{"recipe_id": "r1", "servings": 4}, {"recipe_id": "r2", "servings": 4}],
        recipes=recipes,
        lang="en",
    )
    assert shopping == [
        {
            "name": "Milk",
            "amount": 1.0,
            "unit": "l",
            "kitchen_hint": "~5 cups",
        }
    ]


def test_build_shopping_list_invalid_servings():
    recipe = Recipe(
        id="r1",
        name="Krep",
        name_en="Crepes",
        servings=4,
        ingredients=[Ingredient("Süt", 200, "ml")],
    )
    with pytest.raises(InvalidServingsError):
        build_shopping_list([{"recipe_id": "r1", "servings": 0}], recipes=[recipe])
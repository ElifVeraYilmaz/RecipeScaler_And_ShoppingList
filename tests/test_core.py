# Test framework import
import pytest

# Domain exceptions and core models under test
from app.exceptions import IncompatibleUnitError, InvalidServingsError, RecipeNotFoundError
from app.models import Ingredient, Recipe
# Service-layer search, loader, and shopping list builders
from app.services import (
    build_shopping_list,
    build_shopping_list_grouped,
    find_recipe_by_id,
    load_recipes,
    search_recipes_by_ingredient,
)
# Unit formatting and kitchen-hint helpers
from app.unit_converter import format_amount, format_kitchen_hint


# Verify ingredient multiplication scaling and case-insensitive merging
def test_ingredient_scaling_and_merging():
    flour = Ingredient("Un", 300, "g")
    scaled = flour * 2
    assert scaled.amount == 600
    assert scaled.unit == "g"

    merged = scaled + Ingredient("un", 400, "g")
    assert merged.amount == 1000
    assert merged.unit == "g"


# Verify metric rollover from g/ml to kg/l at threshold values
def test_format_amount_metric_rollover():
    assert format_amount(1500, "g") == (1.5, "kg")
    assert format_amount(1000, "ml") == (1.0, "l")


# Verify ingredient search and merged Turkish shopping-list output with kitchen hints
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


# Verify recipe-grouped shopping list preserves recipe order and per-group items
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


# Verify adding incompatible unit categories raises IncompatibleUnitError
def test_incompatible_unit_raises():
    with pytest.raises(IncompatibleUnitError):
        _ = Ingredient("Süt", 200, "ml") + Ingredient("Süt", 100, "g")


# Verify invalid serving counts and missing recipe IDs raise domain errors
def test_invalid_servings_and_missing_recipe():
    recipe = Recipe(id="r1", name="Krep", name_en="Crepes", servings=4, ingredients=[])
    with pytest.raises(InvalidServingsError):
        recipe.scale(0)

    with pytest.raises(RecipeNotFoundError):
        find_recipe_by_id([recipe], "yok")


# Verify cup + tablespoon kitchen hints and suppression for count units
def test_kitchen_hint_cup_plus_tbsp():
    hint_tr = format_kitchen_hint("Un", 400.0, "g", lang="tr")
    assert hint_tr is not None
    assert "su bardağı" in hint_tr
    assert "yemek kaşığı" in hint_tr

    assert format_kitchen_hint("Yumurta", 1.5, "adet", lang="tr") is None


# Verify bilingual alias consolidation in English shopping lists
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


# Verify shopping-list builder rejects non-positive serving overrides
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


# Verify Air Fryer Souffle loads from JSON and scales servings cleanly
def test_airfryer_souffle_scaling():
    recipes = load_recipes()
    souffle = find_recipe_by_id(recipes, "airfryer_souffle")
    assert souffle.name_en == "Air Fryer Souffle"
    assert souffle.servings == 2

    scaled = souffle.scale(4)
    egg = next(i for i in scaled.ingredients if i.name.lower() == "yumurta")
    flour = next(i for i in scaled.ingredients if i.name.lower() == "un")
    cocoa = next(i for i in scaled.ingredients if i.name.lower() == "kakao")

    assert egg.amount == 2
    assert flour.amount == 120
    assert cocoa.amount == 20
import json
from pathlib import Path
from typing import Dict, Iterable, List, Optional

from app.exceptions import RecipeNotFoundError
from app.models import Ingredient, Recipe
from app.unit_converter import format_amount, format_kitchen_hint, to_base_amount

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "recipes.json"

BASE_UNIT_BY_CATEGORY = {
    "mass": "g",
    "volume": "ml",
    "count": "adet",
}


def load_recipes(data_path: Path = DEFAULT_DATA_PATH) -> List[Recipe]:
    """Load recipes from JSON and convert them into Recipe domain objects."""
    with open(data_path, "r", encoding="utf-8") as file:
        raw_recipes = json.load(file)

    recipes: List[Recipe] = []
    for item in raw_recipes:
        ingredients = [
            Ingredient(
                name=ing["name"],
                amount=ing["amount"],
                unit=ing["unit"],
            )
            for ing in item.get("ingredients", [])
        ]
        recipes.append(
            Recipe(
                id=item["id"],
                name=item["name"],
                name_en=item.get("name_en", item["name"]),
                servings=item["servings"],
                ingredients=ingredients,
                steps=item.get("steps", []),
                category=item.get("category", "other"),
            )
        )
    return recipes


def find_recipe_by_id(recipes: Iterable[Recipe], recipe_id: str) -> Recipe:
    """Return a single recipe by ID, or raise RecipeNotFoundError."""
    for recipe in recipes:
        if recipe.id == recipe_id:
            return recipe
    raise RecipeNotFoundError(f"Recipe not found: {recipe_id}")


def search_recipes_by_ingredient(recipes: List[Recipe], query: str) -> List[Recipe]:
    """Search recipes by ingredient name using a generator to avoid extra lists."""
    clean_query = (query or "").strip().lower()
    if not clean_query:
        return list(recipes)

    def matching_recipes():
        for recipe in recipes:
            if any(clean_query in ing.name.lower() for ing in recipe.ingredients):
                yield recipe

    return list(matching_recipes())


def filter_recipes_by_category(recipes: List[Recipe], category: str) -> List[Recipe]:
    """Filter recipes by category key unless 'all' or empty is selected."""
    clean_category = (category or "").strip().lower()
    if not clean_category or clean_category == "all":
        return list(recipes)
    return [
        recipe
        for recipe in recipes
        if (getattr(recipe, "category", "other") or "other").lower() == clean_category
    ]


def build_shopping_list(
    selected_items: List[Dict],
    recipes: Optional[List[Recipe]] = None,
    lang: str = "tr",
) -> List[Dict]:
    """Merge scaled ingredients from selected recipes into one shopping list."""
    recipe_pool = recipes if recipes is not None else load_recipes()
    totals: Dict[tuple, float] = {}

    for selection in selected_items:
        recipe = find_recipe_by_id(recipe_pool, selection["recipe_id"])
        target_servings = int(selection["servings"])
        scaled_ingredients = recipe.scale(target_servings)

        for ing in scaled_ingredients:
            base_amount, category = to_base_amount(ing.amount, ing.unit)
            key = (ing.name.strip().lower(), ing.name.strip(), category)
            totals[key] = totals.get(key, 0.0) + base_amount

    shopping_list: List[Dict] = []
    for (_, display_name, category), total_base in totals.items():
        base_unit = BASE_UNIT_BY_CATEGORY[category]
        shown_amount, shown_unit = format_amount(total_base, base_unit)
        kitchen_hint = format_kitchen_hint(display_name, shown_amount, shown_unit, lang=lang)
        shopping_list.append(
            {
                "name": display_name,
                "amount": shown_amount,
                "unit": shown_unit,
                "kitchen_hint": kitchen_hint,
            }
        )

    return shopping_list


def build_shopping_list_grouped(
    selected_items: List[Dict],
    recipes: Optional[List[Recipe]] = None,
    lang: str = "tr",
) -> List[Dict]:
    """Group scaled ingredients by recipe so each recipe renders in its own box."""
    recipe_pool = recipes if recipes is not None else load_recipes()
    groups: Dict[str, Dict] = {}

    for selection in selected_items:
        recipe_id = selection["recipe_id"]
        recipe = find_recipe_by_id(recipe_pool, recipe_id)
        target_servings = int(selection["servings"])
        scaled_ingredients = recipe.scale(target_servings)

        recipe_title = recipe.name_en if lang == "en" else recipe.name

        if recipe_id not in groups:
            groups[recipe_id] = {
                "recipe_id": recipe_id,
                "recipe_name": recipe_title,
                "servings_total": 0,
                "totals": {},
            }

        groups[recipe_id]["servings_total"] += target_servings
        totals = groups[recipe_id]["totals"]

        for ing in scaled_ingredients:
            base_amount, category = to_base_amount(ing.amount, ing.unit)
            key = (ing.name.strip().lower(), ing.name.strip(), category)
            totals[key] = totals.get(key, 0.0) + base_amount

    grouped_list: List[Dict] = []
    for group in groups.values():
        items: List[Dict] = []
        for (_, display_name, category), total_base in group["totals"].items():
            base_unit = BASE_UNIT_BY_CATEGORY[category]
            shown_amount, shown_unit = format_amount(total_base, base_unit)
            items.append(
                {
                    "name": display_name,
                    "amount": shown_amount,
                    "unit": shown_unit,
                    "kitchen_hint": format_kitchen_hint(
                        display_name, shown_amount, shown_unit, lang=lang
                    ),
                }
            )

        grouped_list.append(
            {
                "recipe_id": group["recipe_id"],
                "recipe_name": group["recipe_name"],
                "servings_total": group["servings_total"],
                "items": items,
            }
        )

    return grouped_list
# Standard library imports for JSON parsing, regex cleanup, paths, and typing
import json
import re
from pathlib import Path
from typing import Dict, Iterable, List, Optional

# Domain exceptions, models, and unit conversion helpers
from app.exceptions import InvalidServingsError, RecipeNotFoundError
from app.models import Ingredient, Recipe
from app.unit_converter import format_amount, format_kitchen_hint, to_base_amount

# Default location of the JSON recipe catalog
DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "recipes.json"

# Canonical base units for each measurement category
BASE_UNIT_BY_CATEGORY = {
    "mass": "g",
    "volume": "ml",
    "count": "adet",
}

# Map TR/EN ingredient variants to canonical keys for deduplication and merging
INGREDIENT_ALIASES = {
    "milk": "milk",
    "süt": "milk",
    "egg": "egg",
    "eggs": "egg",
    "yumurta": "egg",
    "yumurtalar": "egg",
    "flour": "flour",
    "un": "flour",
    "sugar": "sugar",
    "toz şeker": "sugar",
    "şeker": "sugar",
    "butter": "butter",
    "tereyağı": "butter",
    "tereyagi": "butter",
    "salt": "salt",
    "tuz": "salt",
    "water": "water",
    "su": "water",
    "oil": "vegetable_oil",
    "yağ": "vegetable_oil",
    "sıvı yağ": "vegetable_oil",
    "sivi yag": "vegetable_oil",
    "vegetable oil": "vegetable_oil",
    "olive oil": "olive_oil",
    "zeytinyağı": "olive_oil",
    "zeytinyagi": "olive_oil",
    "chicken breast": "chicken_breast",
    "tavuk göğsü": "chicken_breast",
    "tavuk gogsu": "chicken_breast",
    "onion": "onion",
    "soğan": "onion",
    "sogan": "onion",
    "tomato": "tomato",
    "domates": "tomato",
    "chocolate": "chocolate",
    "çikolata": "chocolate",
    "cikolata": "chocolate",
    "cocoa": "cocoa",
    "cocoa powder": "cocoa",
    "kakao": "cocoa",
    "vanilla sugar": "vanilla_sugar",
    "şekerli vanilin": "vanilla_sugar",
    "sekerli vanilin": "vanilla_sugar",
    "baking powder": "baking_powder",
    "kabartma tozu": "baking_powder",
}

# Bilingual search synonyms used when filtering recipes by ingredient
INGREDIENT_SEARCH_SYNONYMS = {
    "egg": {"egg", "eggs", "yumurta", "yumurtalar"},
    "eggs": {"egg", "eggs", "yumurta", "yumurtalar"},
    "yumurta": {"egg", "eggs", "yumurta", "yumurtalar"},
    "yumurtalar": {"egg", "eggs", "yumurta", "yumurtalar"},
    "flour": {"flour", "un"},
    "un": {"flour", "un"},
    "milk": {"milk", "süt"},
    "süt": {"milk", "süt"},
    "sugar": {"sugar", "toz şeker", "şeker"},
    "toz şeker": {"sugar", "toz şeker", "şeker"},
    "şeker": {"sugar", "toz şeker", "şeker"},
    "butter": {"butter", "tereyağı", "tereyagi"},
    "tereyağı": {"butter", "tereyağı", "tereyagi"},
    "tereyagi": {"butter", "tereyağı", "tereyagi"},
    "salt": {"salt", "tuz"},
    "tuz": {"salt", "tuz"},
    "water": {"water", "su"},
    "su": {"water", "su"},
    "oil": {"oil", "vegetable oil", "olive oil", "yağ", "sıvı yağ", "sivi yag", "zeytinyağı", "zeytinyagi"},
    "yağ": {"oil", "vegetable oil", "olive oil", "yağ", "sıvı yağ", "sivi yag", "zeytinyağı", "zeytinyagi"},
    "sıvı yağ": {"oil", "vegetable oil", "yağ", "sıvı yağ", "sivi yag"},
    "vegetable oil": {"oil", "vegetable oil", "yağ", "sıvı yağ", "sivi yag"},
    "olive oil": {"oil", "olive oil", "zeytinyağı", "zeytinyagi"},
    "zeytinyağı": {"oil", "olive oil", "zeytinyağı", "zeytinyagi"},
    "zeytinyagi": {"oil", "olive oil", "zeytinyağı", "zeytinyagi"},
    "chicken": {"chicken", "chicken breast", "tavuk", "tavuk göğsü", "tavuk gogsu"},
    "tavuk": {"chicken", "chicken breast", "tavuk", "tavuk göğsü", "tavuk gogsu"},
    "onion": {"onion", "soğan", "sogan"},
    "soğan": {"onion", "soğan", "sogan"},
    "tomato": {"tomato", "domates"},
    "domates": {"tomato", "domates"},
    "chocolate": {"chocolate", "çikolata", "cikolata"},
    "çikolata": {"chocolate", "çikolata", "cikolata"},
    "kakao": {"kakao", "cocoa", "cocoa powder"},
    "cocoa": {"kakao", "cocoa", "cocoa powder"},
    "cocoa powder": {"kakao", "cocoa", "cocoa powder"},
    "şekerli vanilin": {"şekerli vanilin", "sekerli vanilin", "vanilla sugar"},
    "vanilla sugar": {"şekerli vanilin", "sekerli vanilin", "vanilla sugar"},
    "kabartma tozu": {"kabartma tozu", "baking powder"},
    "baking powder": {"kabartma tozu", "baking powder"},
}

# Localized display names keyed by canonical ingredient identifier
DISPLAY_NAMES = {
    "milk": {"tr": "Süt", "en": "Milk"},
    "egg": {"tr": "Yumurta", "en": "Eggs"},
    "flour": {"tr": "Un", "en": "Flour"},
    "sugar": {"tr": "Şeker", "en": "Sugar"},
    "butter": {"tr": "Tereyağı", "en": "Butter"},
    "salt": {"tr": "Tuz", "en": "Salt"},
    "water": {"tr": "Su", "en": "Water"},
    "vegetable_oil": {"tr": "Sıvı Yağ", "en": "Vegetable Oil"},
    "olive_oil": {"tr": "Zeytinyağı", "en": "Olive oil"},
    "chicken_breast": {"tr": "Tavuk Göğsü", "en": "Chicken Breast"},
    "onion": {"tr": "Soğan", "en": "Onion"},
    "tomato": {"tr": "Domates", "en": "Tomato"},
    "chocolate": {"tr": "Çikolata", "en": "Chocolate"},
    "cocoa": {"tr": "Kakao", "en": "Cocoa Powder"},
    "vanilla_sugar": {"tr": "Şekerli Vanilin", "en": "Vanilla Sugar"},
    "baking_powder": {"tr": "Kabartma Tozu", "en": "Baking Powder"},
}

# Localized measurement unit labels for UI rendering
UNIT_LABELS = {
    "adet": {"tr": "adet", "en": "pcs"},
    "g": {"tr": "g", "en": "g"},
    "kg": {"tr": "kg", "en": "kg"},
    "ml": {"tr": "ml", "en": "ml"},
    "l": {"tr": "l", "en": "l"},
}


# Load recipes from JSON and convert them into Recipe domain objects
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
                steps_en=item.get("steps_en", []),
                category=item.get("category", "other"),
            )
        )
    return recipes


# Return a single recipe by ID, or raise RecipeNotFoundError
def find_recipe_by_id(recipes: Iterable[Recipe], recipe_id: str) -> Recipe:
    """Return a single recipe by ID, or raise RecipeNotFoundError."""
    for recipe in recipes:
        if recipe.id == recipe_id:
            return recipe
    raise RecipeNotFoundError(f"Recipe not found: {recipe_id}")


# Search recipes by ingredient name using a generator and TR/EN synonyms
def search_recipes_by_ingredient(recipes: List[Recipe], query: str) -> List[Recipe]:
    """Search recipes by ingredient name using a generator and TR/EN synonyms."""
    clean_query = " ".join((query or "").strip().lower().split())
    if not clean_query:
        return list(recipes)

    terms = {clean_query}
    terms.update(INGREDIENT_SEARCH_SYNONYMS.get(clean_query, ()))

    # Lazily yield recipes whose ingredients match any expanded search term
    def matching_recipes():
        for recipe in recipes:
            if any(
                term in ing.name.lower()
                for ing in recipe.ingredients
                for term in terms
            ):
                yield recipe

    return list(matching_recipes())


# Filter recipes by category key unless 'all' or empty is selected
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


# Normalize ingredient names across TR/EN aliases so duplicates merge
def _canonical_ingredient_key(name: str) -> str:
    """Normalize ingredient names across TR/EN aliases so duplicates merge."""
    without_notes = re.sub(r"\([^)]*\)", "", name or "")
    cleaned = " ".join(without_notes.strip().lower().split())
    return INGREDIENT_ALIASES.get(cleaned, cleaned)


# Return localized display name for an ingredient when known
def _format_ingredient_name(canonical_key: str, fallback_name: str, lang: str) -> str:
    """Return localized display name for an ingredient when known."""
    normalized_lang = "en" if lang == "en" else "tr"
    localized = DISPLAY_NAMES.get(canonical_key)
    if localized:
        return localized[normalized_lang]
    return fallback_name.strip()


# Public helper to localize an ingredient name for detail views and drawers
def localize_ingredient_name(name: str, lang: str = "tr") -> str:
    """Public helper to localize an ingredient name for detail views and drawers."""
    canonical_key = _canonical_ingredient_key(name)
    return _format_ingredient_name(canonical_key, name, lang=lang)


# Public helper to localize display units (e.g., adet -> pcs in EN)
def localize_unit(unit: str, lang: str = "tr") -> str:
    """Public helper to localize display units (e.g., adet -> pcs in EN)."""
    cleaned = (unit or "").strip().lower()
    normalized_lang = "en" if lang == "en" else "tr"
    if cleaned in UNIT_LABELS:
        return UNIT_LABELS[cleaned][normalized_lang]
    return (unit or "").strip()


# Aggregate scaled ingredients by canonical name and unit category (merged or grouped)
def _accumulate_ingredients(
    selected_items: List[Dict],
    recipe_pool: List[Recipe],
    lang: str,
    group_by_recipe: bool = False,
) -> Dict:
    """Aggregate scaled ingredients by canonical name and unit category."""
    totals: Dict[tuple, Dict] = {}
    groups: Dict[str, Dict] = {}

    # Scale each selected recipe and accumulate base-unit totals
    for selection in selected_items:
        recipe_id = (selection.get("recipe_id") or "").strip()
        recipe = find_recipe_by_id(recipe_pool, recipe_id)

        target_servings = int(selection.get("servings", recipe.servings))
        if target_servings <= 0:
            raise InvalidServingsError(f"Invalid servings: {target_servings}")

        scaled_ingredients = recipe.scale(target_servings)

        if group_by_recipe:
            recipe_title = (
                (recipe.name_en or recipe.name) if lang == "en" else recipe.name
            )
            if recipe_id not in groups:
                groups[recipe_id] = {
                    "recipe_id": recipe_id,
                    "recipe_name": recipe_title,
                    "servings_total": 0,
                    "totals": {},
                }
            groups[recipe_id]["servings_total"] += target_servings
            target_totals = groups[recipe_id]["totals"]
        else:
            target_totals = totals

        for ing in scaled_ingredients:
            base_amount, category = to_base_amount(ing.amount, ing.unit)
            safe_category = category if category in BASE_UNIT_BY_CATEGORY else "count"
            canonical_key = _canonical_ingredient_key(ing.name)
            merge_key = (canonical_key, safe_category)

            if merge_key not in target_totals:
                target_totals[merge_key] = {
                    "canonical_key": canonical_key,
                    "fallback_name": ing.name.strip(),
                    "amount": 0.0,
                }
            target_totals[merge_key]["amount"] += base_amount

    return {"totals": totals, "groups": groups}


# Convert accumulated base amounts into formatted, sorted shopping list entries
def _finalize_items(raw_totals: Dict[tuple, Dict], lang: str) -> List[Dict]:
    """Convert accumulated base amounts into formatted shopping list entries."""
    items: List[Dict] = []
    for (_, safe_category), entry in raw_totals.items():
        base_unit = BASE_UNIT_BY_CATEGORY[safe_category]
        shown_amount, shown_unit = format_amount(entry["amount"], base_unit)
        display_name = _format_ingredient_name(
            entry["canonical_key"],
            entry["fallback_name"],
            lang=lang,
        )
        kitchen_hint = format_kitchen_hint(display_name, shown_amount, shown_unit, lang=lang)
        items.append(
            {
                "name": display_name,
                "amount": shown_amount,
                "unit": shown_unit,
                "kitchen_hint": kitchen_hint,
            }
        )
    items.sort(key=lambda x: x["name"].lower())
    return items


# Merge scaled ingredients from selected recipes into one shopping list
def build_shopping_list(
    selected_items: List[Dict],
    recipes: Optional[List[Recipe]] = None,
    lang: str = "tr",
) -> List[Dict]:
    """Merge scaled ingredients from selected recipes into one shopping list."""
    recipe_pool = recipes if recipes is not None else load_recipes()
    aggregated = _accumulate_ingredients(
        selected_items=selected_items,
        recipe_pool=recipe_pool,
        lang=lang,
        group_by_recipe=False,
    )
    return _finalize_items(aggregated["totals"], lang=lang)


# Group scaled ingredients by recipe so each recipe renders in its own box
def build_shopping_list_grouped(
    selected_items: List[Dict],
    recipes: Optional[List[Recipe]] = None,
    lang: str = "tr",
) -> List[Dict]:
    """Group scaled ingredients by recipe so each recipe renders in its own box."""
    recipe_pool = recipes if recipes is not None else load_recipes()
    aggregated = _accumulate_ingredients(
        selected_items=selected_items,
        recipe_pool=recipe_pool,
        lang=lang,
        group_by_recipe=True,
    )

    grouped_list: List[Dict] = []
    for group in aggregated["groups"].values():
        grouped_list.append(
            {
                "recipe_id": group["recipe_id"],
                "recipe_name": group["recipe_name"],
                "servings_total": group["servings_total"],
                "items": _finalize_items(group["totals"], lang=lang),
            }
        )

    return grouped_list
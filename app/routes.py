# Flask routing, session, and response utilities
from flask import Blueprint, jsonify, redirect, render_template, request, session, url_for

# Domain exceptions for invalid servings or missing recipes
from app.exceptions import InvalidServingsError, RecipeNotFoundError
# Service-layer helpers for recipe loading, filtering, scaling, and localization
from app.services import (
    build_shopping_list,
    build_shopping_list_grouped,
    filter_recipes_by_category,
    find_recipe_by_id,
    load_recipes,
    localize_ingredient_name,
    localize_unit,
    search_recipes_by_ingredient,
)
# Language normalization helper
from app.translations import get_lang
# Amount formatting helper
from app.unit_converter import format_amount

# Main application blueprint
bp = Blueprint("main", __name__)


# Read selected recipes from session so state stays lightweight
def _get_selected_items() -> list:
    """Read selected recipes from session so state stays lightweight."""
    return list(session.get("selected_items", []))


# Normalize comma-separated ingredient terms while preserving clean display text
def _normalize_multi_query(raw_query: str) -> str:
    """Normalize comma-separated ingredient terms while preserving clean display text."""
    parts = [part.strip() for part in (raw_query or "").split(",") if part.strip()]
    seen = set()
    unique_parts = []
    for part in parts:
        key = part.lower()
        if key not in seen:
            seen.add(key)
            unique_parts.append(part)
    return ", ".join(unique_parts)


# Format numbers so whole values have no ".0" and decimals keep only needed digits
def _format_clean_amount(amount: float, unit: str) -> int | float:
    formatted_val, _ = format_amount(amount, unit)
    val = float(formatted_val)
    if abs(val - round(val)) < 1e-9:
        return int(round(val))
    return round(val, 2)


# Home page: supports multi-ingredient search and category filtering
@bp.route("/")
def index():
    raw_query = request.args.get("q", "")
    query = _normalize_multi_query(raw_query)
    selected_category = request.args.get("category", "all").strip().lower()
    recipes = load_recipes()

    # Combine matches across multiple comma-separated ingredient terms without duplicates
    terms = [term.strip() for term in query.split(",") if term.strip()]
    if len(terms) > 1:
        matched = []
        seen_ids = set()
        for term in terms:
            for recipe in search_recipes_by_ingredient(recipes, term):
                recipe_key = getattr(recipe, "id", id(recipe))
                if recipe_key not in seen_ids:
                    seen_ids.add(recipe_key)
                    matched.append(recipe)
        filtered_recipes = matched
    else:
        filtered_recipes = search_recipes_by_ingredient(recipes, query)

    filtered_recipes = filter_recipes_by_category(filtered_recipes, selected_category)
    selected_items = _get_selected_items()

    return render_template(
        "index.html",
        recipes=filtered_recipes,
        query=query,
        selected_category=selected_category,
        selected_count=len(selected_items),
    )


# Recipe detail page with serving scaling and localized ingredient labels
@bp.route("/recipe/<recipe_id>")
def recipe_detail(recipe_id: str):
    servings_raw = request.args.get("servings", type=int)
    recipes = load_recipes()
    lang = get_lang(session.get("lang"))

    # Validate recipe existence and target serving count before scaling
    try:
        recipe = find_recipe_by_id(recipes, recipe_id)
        target_servings = servings_raw if servings_raw else recipe.servings
        scaled_ingredients = recipe.scale(target_servings)
    except (RecipeNotFoundError, InvalidServingsError) as exc:
        return render_template("error.html", message=str(exc)), 400

    localized_ingredients = [
        {
            "name": localize_ingredient_name(ing.name, lang=lang),
            "amount": _format_clean_amount(ing.amount, ing.unit),
            "unit": localize_unit(ing.unit, lang=lang),
        }
        for ing in scaled_ingredients
    ]

    return render_template(
        "recipe_detail.html",
        recipe=recipe,
        target_servings=target_servings,
        scaled_ingredients=scaled_ingredients,
        localized_ingredients=localized_ingredients,
        selected_count=len(_get_selected_items()),
    )


# Append a scaled recipe entry to the session-backed shopping list
@bp.route("/shopping-list/add", methods=["POST"])
def add_to_shopping_list():
    recipe_id = request.form.get("recipe_id", "").strip()
    servings = request.form.get("servings", type=int) or 1

    items = _get_selected_items()
    items.append({"recipe_id": recipe_id, "servings": servings})
    session["selected_items"] = items

    return redirect(request.referrer or url_for("main.index"))


# Shopping list view with both consolidated and recipe-grouped breakdowns
@bp.route("/shopping-list")
def shopping_list():
    recipes = load_recipes()
    selected_items = _get_selected_items()
    lang = get_lang(session.get("lang"))

    try:
        merged_items = build_shopping_list(selected_items, recipes=recipes, lang=lang)
        grouped_items = build_shopping_list_grouped(selected_items, recipes=recipes, lang=lang)
    except (RecipeNotFoundError, InvalidServingsError) as exc:
        return render_template("error.html", message=str(exc)), 400

    for item in merged_items:
        if "amount" in item and "unit" in item:
            item["amount"] = _format_clean_amount(item["amount"], item["unit"])

    for group in grouped_items:
        for item in group.get("items", []):
            if "amount" in item and "unit" in item:
                item["amount"] = _format_clean_amount(item["amount"], item["unit"])

    return render_template(
        "shopping_list.html",
        items=merged_items,
        grouped_items=grouped_items,
        selected_items=selected_items,
        selected_count=len(selected_items),
    )


# Clear all selected recipes; returns JSON for AJAX/drawer callers or redirects for forms
@bp.route("/shopping-list/clear", methods=["POST"])
def clear_shopping_list():
    session.pop("selected_items", None)
    wants_json = (
        request.headers.get("X-Requested-With") == "XMLHttpRequest"
        or (
            request.accept_mimetypes.accept_json
            and not request.accept_mimetypes.accept_html
        )
    )
    if wants_json:
        return jsonify({"ok": True, "selected_count": 0})
    return redirect(request.referrer or url_for("main.shopping_list"))


# JSON API endpoint to compute merged and grouped shopping lists from submitted items
@bp.route("/api/shopping-list", methods=["POST"])
def api_shopping_list():
    payload = request.get_json(silent=True) or {}
    selected_items = payload.get("items", [])
    lang = get_lang(session.get("lang"))

    try:
        recipes = load_recipes()
        merged_items = build_shopping_list(selected_items, recipes=recipes, lang=lang)
        grouped_items = build_shopping_list_grouped(selected_items, recipes=recipes, lang=lang)
    except (RecipeNotFoundError, InvalidServingsError) as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify({"items": merged_items, "grouped_items": grouped_items})


# Persist the chosen UI language in session and return to the referring page
@bp.route("/lang/<lang>")
def set_language(lang: str):
    session["lang"] = get_lang(lang)
    return redirect(request.referrer or url_for("main.index"))
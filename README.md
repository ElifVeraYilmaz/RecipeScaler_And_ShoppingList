# CUZINY — Smart Recipe Scaler & Shopping List

**Live Demo:** https://recipescaler-and-shoppinglist-1.onrender.com/

**Scale servings without math headaches, merge ingredients across recipes, and cook in TR or EN.**

- **Course:** SE307 (Python Programming)
- **Mode:** Individual
- **Author:** Elif Vera Yılmaz
- **Repository:** https://github.com/ElifVeraYilmaz/RecipeScaler_And_ShoppingList

## Why CUZINY

Most recipe apps either dump raw ingredient lists without portion math or force you to manually add up overlapping items before grocery shopping. **CUZINY** is a Flask web application built around clean domain modeling and bilingual usability—turning JSON recipe data (`data/recipes.json`) into scaled portions, smart unit conversions, and synced shopping checklists.

## Key Features

- **Unit-Aware Scaling:** `Ingredient` dataclasses (`__mul__`, `__add__`) scale recipes accurately for any serving count while keeping whole numbers clean and preserving meaningful decimals.
- **Automatic Metric Rollover & Kitchen Hints:** Converts between base and scaled metric units (`g`/`kg`, `ml`/`l`, `adet`/`pcs`) and surfaces approximate kitchen hints (`cups`/`tbsp`) where helpful.
- **Synonym-Aware Multi-Ingredient Search & Filtering:** Search across Turkish and English ingredient synonyms (e.g., *yumurta* ↔ *eggs*), combine multiple ingredients, and filter by category.
- **Consolidated + Recipe-Grouped Shopping Lists:** View both a merged grocery list (with remaining-amount calculation as you check off items) and per-recipe breakdowns, synced with `localStorage`.
- **Full TR / EN Localization:** Switch UI copy, units, and ingredient labels dynamically without losing session state.
- **Built-In Kitchen Timer:** Track cooking steps directly inside the workflow.
- **Privacy-First by Design:** No SQL database, no login walls, and no personal data or password storage.

## Project Structure

```text
app/
├── routes.py          # Flask routes, session state, and API endpoints
├── services.py        # Filtering, scaling orchestration, localization & merging
├── unit_converter.py  # Base-unit normalization, rollover & kitchen hints
├── translations.py    # TR/EN UI strings, unit labels & ingredient mappings
├── models.py          # Recipe and Ingredient domain models
├── exceptions.py      # Domain validation errors
└── templates/         # Jinja2 views (index, recipe_detail, shopping_list)
data/recipes.json      # Recipe catalog (including Air Fryer Souffle)
tests/               # Pytest unit and integration suite
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 run.py
```

Open `http://127.0.0.1:5000` (or visit the live demo above), scale a recipe (try **Air Fryer Souffle**), add it to the shopping list, and toggle **EN / TR**.

## Running Tests

```bash
pytest -v
```
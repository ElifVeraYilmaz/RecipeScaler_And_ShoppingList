# CUZINY — Smart Recipe Scaler & Shopping List

**Live Demo:** https://recipescaler-and-shoppinglist-1.onrender.com/  
**Repository:** https://github.com/ElifVeraYilmaz/RecipeScaler_And_ShoppingList  
**Presentation Video (Google Drive):** 

- **Course:** SE307 (Python Programming)
- **Mode:** Individual
- **Author & Contribution:** Elif Vera Yılmaz — Domain modeling (`Ingredient`, `Recipe`), unit conversion, Flask routes & templates, TR/EN localization, shopping-list consolidation, `data/recipes.json`, and `pytest` test suite.

## Project Overview

CUZINY is a Flask web application built around Python domain logic and a JSON recipe dataset (`data/recipes.json`), designed to eliminate manual portion math and merge overlapping ingredients across recipes. It uses no SQL database, no user authentication, and no personal data or password storage.

### Key Features
- **Unit-Aware Scaling:** `Ingredient` dataclasses (`__mul__`, `__add__`) scale serving counts accurately while normalizing units and keeping numbers clean.
- **Automatic Metric Rollover & Kitchen Hints:** Converts between metric units (`g`/`kg`, `ml`/`l`) and displays approximate kitchen hints where helpful.
- **Multi-Ingredient Search & Filtering:** Search across Turkish and English ingredient synonyms and filter by category.
- **Consolidated & Recipe-Grouped Shopping Lists:** Merge overlapping ingredients with remaining-amount tracking and per-recipe breakdowns (`localStorage`).
- **TR / EN Localization & Kitchen Timer:** Session-based language switching and a built-in timer during cooking steps.

## Project Structure & Main Components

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

- **Component Interaction:** `routes.py` reads session language/state and delegates requests to `services.py`; `services.py` builds `Recipe`/`Ingredient` objects from `data/recipes.json`, applies `models.py` operators, and uses `unit_converter.py` and `translations.py` before rendering templates.

## How to Run

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 run.py
```

Open `http://127.0.0.1:5000` (or the live demo link above).

## Running Tests

```bash
pytest -v
```
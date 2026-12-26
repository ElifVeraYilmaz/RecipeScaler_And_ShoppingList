# CUZINY — Recipe Scaler & Shopping List

- **Course:** SE307 (Python Programming)
- **Mode:** Individual
- **Author:** Elif Vera Yılmaz
- **Repository:** https://github.com/ElifVeraYilmaz/RecipeScaler_And_ShoppingList

## What It Does

CUZINY is a Flask web application backed by JSON recipe data (`data/recipes.json`). It supports multi-ingredient search (with TR/EN synonyms), category filtering, unit-aware serving scaling (`Ingredient` dataclasses with `__mul__` and `__add__`), automatic metric rollover (`g`/`kg`, `ml`/`l`), approximate kitchen hints (`cups`/`tbsp`), TR/EN language switching, a built-in kitchen timer, and consolidated or recipe-grouped shopping lists. No SQL database, user authentication, or personal data/password storage is used.

## How to Run

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 run.py
# Domain exception for unsupported or incompatible measurement units
from app.exceptions import IncompatibleUnitError

# Canonical measurement categories and conversion factors to base units (g, ml, adet)
UNIT_CATEGORIES = {
    "g": ("mass", 1.0),
    "kg": ("mass", 1000.0),
    "ml": ("volume", 1.0),
    "l": ("volume", 1000.0),
    "adet": ("count", 1.0),
}

# category: mutfak ölçüsünün beklediği temel kategori ("mass" -> g, "volume" -> ml)
# Approximate cup and tablespoon weights/volumes for common baking and cooking staples
KITCHEN_RATIOS = {
    "un": {"category": "mass", "cup": 125.0, "tbsp": 12.0},
    "flour": {"category": "mass", "cup": 125.0, "tbsp": 12.0},
    "şeker": {"category": "mass", "cup": 200.0, "tbsp": 15.0},
    "sugar": {"category": "mass", "cup": 200.0, "tbsp": 15.0},
    "süt": {"category": "volume", "cup": 200.0, "tbsp": 15.0},
    "milk": {"category": "volume", "cup": 200.0, "tbsp": 15.0},
    "su": {"category": "volume", "cup": 200.0, "tbsp": 15.0},
    "water": {"category": "volume", "cup": 200.0, "tbsp": 15.0},
    "yağ": {"category": "volume", "cup": 190.0, "tbsp": 13.0},
    "sıvı yağ": {"category": "volume", "cup": 190.0, "tbsp": 13.0},
    "zeytinyağı": {"category": "volume", "cup": 190.0, "tbsp": 13.0},
    "zeytinyagi": {"category": "volume", "cup": 190.0, "tbsp": 13.0},
    "oil": {"category": "volume", "cup": 190.0, "tbsp": 13.0},
    "olive oil": {"category": "volume", "cup": 190.0, "tbsp": 13.0},
    "kakao": {"category": "mass", "cup": 100.0, "tbsp": 10.0},
    "cocoa": {"category": "mass", "cup": 100.0, "tbsp": 10.0},
    "cocoa powder": {"category": "mass", "cup": 100.0, "tbsp": 10.0},
    "şekerli vanilin": {"category": "mass", "cup": 200.0, "tbsp": 15.0},
    "vanilla sugar": {"category": "mass", "cup": 200.0, "tbsp": 15.0},
    "kabartma tozu": {"category": "mass", "cup": 180.0, "tbsp": 12.0},
    "baking powder": {"category": "mass", "cup": 180.0, "tbsp": 12.0},
}


# Normalize unit aliases and plurals to canonical unit codes
def normalize_unit(unit: str | None) -> str:
    cleaned = (unit or "").strip().lower()
    if cleaned in {"lt", "liter", "litre", "litres", "liters"}:
        return "l"
    if cleaned in {"gr", "gram", "grams"}:
        return "g"
    if cleaned in {"pcs", "piece", "pieces", "adetler"}:
        return "adet"
    return cleaned


# Resolve a unit's measurement category or raise IncompatibleUnitError
def get_category(unit: str) -> str:
    norm = normalize_unit(unit)
    if norm not in UNIT_CATEGORIES:
        raise IncompatibleUnitError(f"Desteklenmeyen birim: '{unit}'")
    return UNIT_CATEGORIES[norm][0]


# Convert an amount and unit into its base unit value and category
def to_base_amount(amount: float, unit: str) -> tuple[float, str]:
    norm = normalize_unit(unit)
    if norm not in UNIT_CATEGORIES:
        raise IncompatibleUnitError(f"Desteklenmeyen birim: '{unit}'")
    category, factor = UNIT_CATEGORIES[norm]
    return float(amount) * factor, category


# Format amounts into human-readable units (kg/g, l/ml, adet)
def format_amount(amount: float, unit: str) -> tuple[float, str]:
    norm = normalize_unit(unit)
    if norm not in UNIT_CATEGORIES:
        return round(float(amount), 2), norm

    category, _ = UNIT_CATEGORIES[norm]
    value = float(amount)

    if category == "mass":
        if value >= 1000:
            return round(value / 1000.0, 2), "kg"
        return round(value, 1), "g"

    if category == "volume":
        if value >= 1000:
            return round(value / 1000.0, 2), "l"
        return round(value, 1), "ml"

    if abs(value - round(value)) < 1e-9:
        return int(round(value)), "adet"
    return round(value, 2), "adet"


# Internal helper to convert mass/volume values to base units for kitchen hints
def _to_base_amount(amount: float, unit: str | None) -> tuple[float, str, str] | None:
    norm = normalize_unit(unit)
    if norm not in UNIT_CATEGORIES:
        return None

    category, factor = UNIT_CATEGORIES[norm]
    if category not in {"mass", "volume"}:
        return None

    base_unit = "g" if category == "mass" else "ml"
    return float(amount) * factor, base_unit, category


# Build an approximate cup/tablespoon hint for supported ingredients and locales
def format_kitchen_hint(name: str, amount: float, unit: str | None, lang: str = "tr") -> str | None:
    if amount is None or float(amount) <= 0:
        return None

    converted = _to_base_amount(amount, unit)
    if converted is None:
        return None

    base_amount, _, category = converted
    key = " ".join((name or "").strip().lower().split())
    ratios = KITCHEN_RATIOS.get(key)
    if not ratios or ratios["category"] != category:
        return None

    cup_size = ratios["cup"]
    tbsp_size = ratios["tbsp"]
    cups = base_amount / cup_size

    if cups > 5.0:
        return None

    prefix = "≈ " if lang == "tr" else "~"
    cup_label = "su bardağı" if lang == "tr" else "cups"
    tbsp_label = "yemek kaşığı" if lang == "tr" else "tbsp"

    # Combine half-cup increments with rounded tablespoon remainders
    if cups >= 0.5:
        base_cups = int(cups * 2) / 2.0
        remainder = max(0.0, base_amount - (base_cups * cup_size))
        tbsp_raw = remainder / tbsp_size
        tbsp_rounded = round(tbsp_raw * 2) / 2.0

        if tbsp_rounded * tbsp_size >= cup_size * 0.9:
            base_cups += 0.5
            tbsp_rounded = 0.0

        if base_cups > 5.0:
            return None

        cup_part = f"{base_cups:g} {cup_label}"
        if tbsp_rounded >= 0.5:
            return f"{prefix}{cup_part} + {tbsp_rounded:g} {tbsp_label}"
        return f"{prefix}{cup_part}"

    # Fall back to tablespoon-only estimates for smaller quantities
    tbsp = base_amount / tbsp_size
    if tbsp < 0.5:
        return None
    tbsp_value = round(tbsp * 2) / 2.0 if tbsp < 3 else round(tbsp, 1)
    return f"{prefix}{tbsp_value:g} {tbsp_label}"
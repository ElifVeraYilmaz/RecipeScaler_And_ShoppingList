from app.exceptions import IncompatibleUnitError

UNIT_CATEGORIES = {
    "g": ("mass", 1.0),
    "kg": ("mass", 1000.0),
    "ml": ("volume", 1.0),
    "l": ("volume", 1000.0),
    "adet": ("count", 1.0),
}

# category: mutfak ölçüsünün beklediği temel kategori ("mass" -> g, "volume" -> ml)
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
    "oil": {"category": "volume", "cup": 190.0, "tbsp": 13.0},
}


def normalize_unit(unit: str | None) -> str:
    cleaned = (unit or "").strip().lower()
    if cleaned in {"lt", "liter", "litre"}:
        return "l"
    if cleaned in {"gr", "gram", "grams"}:
        return "g"
    if cleaned in {"pcs", "piece", "pieces"}:
        return "adet"
    return cleaned


def get_category(unit: str) -> str:
    norm = normalize_unit(unit)
    if norm not in UNIT_CATEGORIES:
        raise IncompatibleUnitError(f"Desteklenmeyen birim: '{unit}'")
    return UNIT_CATEGORIES[norm][0]


def to_base_amount(amount: float, unit: str) -> tuple[float, str]:
    norm = normalize_unit(unit)
    if norm not in UNIT_CATEGORIES:
        raise IncompatibleUnitError(f"Desteklenmeyen birim: '{unit}'")
    category, factor = UNIT_CATEGORIES[norm]
    return float(amount) * factor, category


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


def _to_base_amount(amount: float, unit: str | None) -> tuple[float, str, str] | None:
    norm = normalize_unit(unit)
    if norm not in UNIT_CATEGORIES:
        return None

    category, factor = UNIT_CATEGORIES[norm]
    if category not in {"mass", "volume"}:
        return None

    base_unit = "g" if category == "mass" else "ml"
    return float(amount) * factor, base_unit, category


def format_kitchen_hint(name: str, amount: float, unit: str | None, lang: str = "tr") -> str | None:
    if amount is None or float(amount) <= 0:
        return None

    converted = _to_base_amount(amount, unit)
    if converted is None:
        return None

    base_amount, _, category = converted
    key = (name or "").strip().lower()
    ratios = KITCHEN_RATIOS.get(key)
    if not ratios or ratios["category"] != category:
        return None

    cups = base_amount / ratios["cup"]
    if cups >= 0.5:
        value = round(cups * 2) / 2 if cups < 2 else round(cups, 1)
        label = "su bardağı" if lang == "tr" else "cups"
        prefix = "≈ " if lang == "tr" else "~"
        return f"{prefix}{value:g} {label}"

    tbsp = base_amount / ratios["tbsp"]
    value = round(tbsp * 2) / 2 if tbsp < 3 else round(tbsp, 1)
    label = "yemek kaşığı" if lang == "tr" else "tbsp"
    prefix = "≈ " if lang == "tr" else "~"
    return f"{prefix}{value:g} {label}"
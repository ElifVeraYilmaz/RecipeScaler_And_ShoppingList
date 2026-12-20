from app.exceptions import IncompatibleUnitError

UNIT_CATEGORIES = {
    "g": ("mass", 1.0),
    "kg": ("mass", 1000.0),
    "ml": ("volume", 1.0),
    "l": ("volume", 1000.0),
    "adet": ("count", 1.0),
}


def normalize_unit(unit: str) -> str:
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

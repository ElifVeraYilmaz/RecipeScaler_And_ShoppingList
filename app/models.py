from __future__ import annotations

# Standard library imports for dataclasses and type annotations
from dataclasses import dataclass, field
from typing import List

# Domain exceptions and unit conversion utilities
from app.exceptions import IncompatibleUnitError, InvalidServingsError
from app.unit_converter import get_category, normalize_unit, to_base_amount


# Represents a single recipe ingredient with normalized units and arithmetic support
@dataclass
class Ingredient:
    name: str
    amount: float
    unit: str

    # Normalize unit representation, validate category, and coerce amount to float
    def __post_init__(self) -> None:
        self.unit = normalize_unit(self.unit)
        get_category(self.unit)
        self.amount = float(self.amount)

    # Scale the ingredient amount by a non-negative multiplier
    def __mul__(self, factor: float) -> Ingredient:
        if factor < 0:
            raise InvalidServingsError("Çarpan negatif olamaz.")
        return Ingredient(name=self.name, amount=self.amount * float(factor), unit=self.unit)

    # Support right-hand multiplication (factor * ingredient)
    def __rmul__(self, factor: float) -> Ingredient:
        return self.__mul__(factor)

    # Combine two ingredients of the same name and compatible unit category into base units
    def __add__(self, other: Ingredient) -> Ingredient:
        if not isinstance(other, Ingredient):
            return NotImplemented
        if self.name.strip().lower() != other.name.strip().lower():
            raise IncompatibleUnitError(
                f"Farklı malzemeler toplanamaz: '{self.name}' ve '{other.name}'"
            )

        cat_a = get_category(self.unit)
        cat_b = get_category(other.unit)
        if cat_a != cat_b:
            raise IncompatibleUnitError(
                f"Uyumsuz birimler toplanamaz: '{self.unit}' ve '{other.unit}'"
            )

        base_a, _ = to_base_amount(self.amount, self.unit)
        base_b, _ = to_base_amount(other.amount, other.unit)
        total_base = base_a + base_b

        if cat_a == "mass":
            return Ingredient(name=self.name, amount=total_base, unit="g")
        if cat_a == "volume":
            return Ingredient(name=self.name, amount=total_base, unit="ml")
        return Ingredient(name=self.name, amount=total_base, unit="adet")


# Represents a recipe with bilingual metadata, ingredients, steps, and scaling support
@dataclass
class Recipe:
    id: str
    name: str
    name_en: str
    servings: int
    ingredients: List[Ingredient] = field(default_factory=list)
    steps: List[str] = field(default_factory=list)
    steps_en: List[str] = field(default_factory=list)
    category: str = "other"

    # Return scaled copies of all ingredients for the requested serving count
    def scale(self, target_servings: int) -> List[Ingredient]:
        if target_servings <= 0:
            raise InvalidServingsError("Porsiyon sayısı 0 veya negatif olamaz.")
        if self.servings <= 0:
            raise InvalidServingsError("Tarifin varsayılan porsiyonu geçersiz.")
        factor = target_servings / self.servings
        return [ing * factor for ing in self.ingredients]
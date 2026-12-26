# Base exception class for all domain errors in the recipe scaler application
class RecipeScalerError(Exception):
    """Proje genelindeki temel hata sınıfı."""


# Raised when attempting to add or merge ingredients with incompatible units
class IncompatibleUnitError(RecipeScalerError):
    """Birbirine dönüştürülemeyen birimler toplanmaya çalışıldığında fırlatılır."""


# Raised when a requested recipe ID cannot be found
class RecipeNotFoundError(RecipeScalerError):
    """Aranan tarif bulunamadığında fırlatılır."""


# Raised when a zero or negative serving count is provided
class InvalidServingsError(RecipeScalerError):
    """Porsiyon sayısı 0 veya negatif girildiğinde fırlatılır."""
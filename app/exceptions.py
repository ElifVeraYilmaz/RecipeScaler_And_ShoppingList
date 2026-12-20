class RecipeScalerError(Exception):
    """Proje genelindeki temel hata sınıfı."""


class IncompatibleUnitError(RecipeScalerError):
    """Birbirine dönüştürülemeyen birimler toplanmaya çalışıldığında fırlatılır."""


class RecipeNotFoundError(RecipeScalerError):
    """Aranan tarif bulunamadığında fırlatılır."""


class InvalidServingsError(RecipeScalerError):
    """Porsiyon sayısı 0 veya negatif girildiğinde fırlatılır."""

TRANSLATIONS = {
    "tr": {
        "brand": "Recipe Scaler",
        "nav_recipes": "Tarifler",
        "nav_shopping_list": "Alışveriş Listesi",
        "recipes_heading": "Tarifler",
        "search_placeholder": "Malzemeye göre ara (ör. un, süt, yumurta)...",
        "search_btn": "Ara",
        "reset_btn": "Sıfırla",
        "servings": "porsiyon",
        "ingredients_count": "malzeme",
        "detail_scale_btn": "Detay & Ölçek",
        "add_to_list_btn": "Listeye Ekle",
        "no_recipes": "Aramaya uygun tarif bulunamadı.",
        "default_servings": "Varsayılan",
        "current_servings": "Şu an",
        "update_servings_btn": "Porsiyon Güncelle",
        "ingredients_heading": "Malzemeler",
        "steps_heading": "Hazırlanışı",
        "add_scaled_btn": "Bu Porsiyonla Listeye Ekle",
        "shopping_heading": "Alışveriş Listesi",
        "clear_list_btn": "Listeyi Temizle",
        "empty_list": "Henüz alışveriş listesine tarif eklenmedi.",
        "error_heading": "Bir hata oluştu",
        "back_home": "Ana Sayfaya Dön",
    },
    "en": {
        "brand": "Recipe Scaler",
        "nav_recipes": "Recipes",
        "nav_shopping_list": "Shopping List",
        "recipes_heading": "Recipes",
        "search_placeholder": "Search by ingredient (e.g. flour, milk, egg)...",
        "search_btn": "Search",
        "reset_btn": "Reset",
        "servings": "servings",
        "ingredients_count": "ingredients",
        "detail_scale_btn": "Detail & Scale",
        "add_to_list_btn": "Add to List",
        "no_recipes": "No recipes matched your search.",
        "default_servings": "Default",
        "current_servings": "Current",
        "update_servings_btn": "Update Servings",
        "ingredients_heading": "Ingredients",
        "steps_heading": "Steps",
        "add_scaled_btn": "Add Scaled Servings to List",
        "shopping_heading": "Shopping List",
        "clear_list_btn": "Clear List",
        "empty_list": "No recipes have been added to the shopping list yet.",
        "error_heading": "Something went wrong",
        "back_home": "Back to Home",
    },
}


def get_lang(session_lang: str | None) -> str:
    return session_lang if session_lang in TRANSLATIONS else "tr"


def get_translations(lang: str) -> dict[str, str]:
    return TRANSLATIONS[get_lang(lang)]

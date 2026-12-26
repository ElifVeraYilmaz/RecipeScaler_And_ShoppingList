# Localized UI strings keyed by language code ("tr" and "en")
TRANSLATIONS = {
    "tr": {
        "brand": "CUZINY",
        "nav_recipes": "Tarifler",
        "nav_shopping_list": "Alışveriş Listesi",
        "recipes_heading": "Tarifler",
        "search_placeholder": "Malzeme ekle (ör. yumurta, süt, un)...",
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
        "timer_min_short": "dk",
        "timer_sec_short": "sn",
        "timer_set_btn": "Ayarla",
        "timer_start_btn": "Başlat",
        "chip_remove_aria": "Malzemeyi kaldır",
    },
    "en": {
        "brand": "CUZINY",
        "nav_recipes": "Recipes",
        "nav_shopping_list": "Shopping List",
        "recipes_heading": "Recipes",
        "search_placeholder": "Add ingredient (e.g. egg, milk, flour)...",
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
        "timer_min_short": "min",
        "timer_sec_short": "sec",
        "timer_set_btn": "Set",
        "timer_start_btn": "Start",
        "chip_remove_aria": "Remove ingredient",
    },
}

# Display labels for normalized and alias measurement units
UNIT_LABELS = {
    "adet": {"tr": "adet", "en": "pcs"},
    "pcs": {"tr": "adet", "en": "pcs"},
    "g": {"tr": "g", "en": "g"},
    "kg": {"tr": "kg", "en": "kg"},
    "ml": {"tr": "ml", "en": "ml"},
    "l": {"tr": "l", "en": "l"},
}


# Normalize session language code, falling back to Turkish
def get_lang(session_lang: str | None) -> str:
    return session_lang if session_lang in TRANSLATIONS else "tr"


# Return the translation dictionary for the active or fallback language
def get_translations(lang: str) -> dict[str, str]:
    return TRANSLATIONS[get_lang(lang)]


# Return a localized unit string, falling back to the trimmed raw unit
def localize_unit_label(unit: str | None, lang: str | None) -> str:
    cleaned = (unit or "").strip().lower()
    current_lang = get_lang(lang)
    if cleaned in UNIT_LABELS:
        return UNIT_LABELS[cleaned][current_lang]
    return (unit or "").strip()
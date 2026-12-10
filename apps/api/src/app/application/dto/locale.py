from typing import Literal, get_args

Locale = Literal["uz", "ru", "en"]
DEFAULT_LOCALE: Locale = "uz"
SUPPORTED_LOCALES: tuple[Locale, ...] = get_args(Locale)

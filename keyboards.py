from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters.callback_data import CallbackData

class FilmCallback(CallbackData, prefix="film"):
    id: int

class LibraryCallback(CallbackData, prefix="lib"):
    library: str
    film: str

# ---------- Inline-кнопки для фільмів ----------
def films_keyboard(films_list: list[dict]):
    builder = InlineKeyboardBuilder()
    for index, film in enumerate(films_list):
        builder.button(
            text=film["name"],
            callback_data=FilmCallback(id=index).pack()
        )
    builder.adjust(1)
    return builder.as_markup()

# ---------- Inline-кнопки для бібліотек ----------
def library_keyboard(library_name: str, films: list[str]):
    builder = InlineKeyboardBuilder()
    for film in films:
        builder.button(
            text=film,
            callback_data=LibraryCallback(library=library_name, film=film).pack()
        )
    builder.adjust(1)
    return builder.as_markup()
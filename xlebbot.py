import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.types import Message
from aiogram.filters import Command, StateFilter
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.client.default import DefaultBotProperties

from config import TOKEN_BOT
from data import (
    get_films,
    add_film,
    create_library,
    get_libraries,
    add_film_to_library,
    remove_film_from_library
)

dp = Dispatcher()

# ---------- FSM ----------
class FilmForm(StatesGroup):
    name = State()
    description = State()
    rating = State()
    genre = State()
    actors = State()
    poster = State()

# ---------- /start ----------
@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "🎬 <b>Команди:</b>\n"
        "/films — всі фільми\n"
        "/libraries — бібліотеки\n"
        "/create_library [назва]\n"
        "/add_to_library [бібліотека] [фільм]\n"
        "/create_film — додати фільм\n\n"
        "❗ Видалення — тільки кнопками"
    )

# ---------- /films ----------
@dp.message(Command("films"))
async def films(message: Message):
    films = get_films()
    if not films:
        await message.answer("📭 Фільмів немає")
        return

    for film in films:
        text = (
            f"<b>{film['name']}</b>\n"
            f"📖 {film['description']}\n"
            f"⭐ {film['rating']}\n"
            f"🎭 {film['genre']}\n"
            f"👥 {', '.join(film['actors'])}"
        )

        kb = InlineKeyboardBuilder()
        kb.button(
            text="🗑 Видалити фільм",
            callback_data=f"delete_film:{film['name']}"
        )
        kb.adjust(1)

        await message.answer(text, reply_markup=kb.as_markup())

# ---------- CALLBACK delete film ----------
@dp.callback_query(lambda c: c.data.startswith("delete_film:"))
async def delete_film_cb(callback: types.CallbackQuery):
    name = callback.data.split(":", 1)[1]
    # Видалення з films.json
    films = get_films()
    films = [f for f in films if f["name"] != name]
    with open("films.json", "w", encoding="utf-8") as f:
        import json
        json.dump(films, f, indent=4, ensure_ascii=False)

    # Видалення з бібліотек
    libs = get_libraries()
    for lib in libs:
        if name in libs[lib]:
            libs[lib].remove(name)
    from data import _save_libraries
    _save_libraries(libs)

    await callback.message.edit_text(f"🗑 Фільм <b>{name}</b> видалено")
    await callback.answer()

# ---------- FSM create film ----------
@dp.message(Command("create_film"))
async def create_film_start(message: Message, state: FSMContext):
    await message.answer("Назва фільму:")
    await state.set_state(FilmForm.name)

@dp.message(StateFilter(FilmForm.name))
async def film_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Опис:")
    await state.set_state(FilmForm.description)

@dp.message(StateFilter(FilmForm.description))
async def film_desc(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("Рейтинг (число):")
    await state.set_state(FilmForm.rating)

@dp.message(StateFilter(FilmForm.rating))
async def film_rating(message: Message, state: FSMContext):
    try:
        await state.update_data(rating=float(message.text))
    except ValueError:
        await message.answer("❗ Введи число")
        return
    await message.answer("Жанр:")
    await state.set_state(FilmForm.genre)

@dp.message(StateFilter(FilmForm.genre))
async def film_genre(message: Message, state: FSMContext):
    await state.update_data(genre=message.text)
    await message.answer("Актори (через кому):")
    await state.set_state(FilmForm.actors)

@dp.message(StateFilter(FilmForm.actors))
async def film_actors(message: Message, state: FSMContext):
    await state.update_data(
        actors=[a.strip() for a in message.text.split(",")]
    )
    await message.answer("Постер:")
    await state.set_state(FilmForm.poster)

@dp.message(StateFilter(FilmForm.poster))
async def film_poster(message: Message, state: FSMContext):
    data = await state.get_data()
    data["poster"] = message.text
    add_film(data)
    await message.answer("✅ Фільм додано")
    await state.clear()

# ---------- /create_library ----------
@dp.message(Command("create_library"))
async def create_lib(message: Message):
    name = message.text.replace("/create_library", "").strip()
    if not name:
        await message.answer("❗ Вкажи назву бібліотеки")
        return
    create_library(name)
    await message.answer(f"📁 Бібліотека <b>{name}</b> створена")

# ---------- /add_to_library ----------
@dp.message(Command("add_to_library"))
async def add_to_lib(message: Message):
    text = message.text[len("/add_to_library"):].strip()
    if " " not in text:
        await message.answer("Використання:\n/add_to_library [бібліотека] [фільм]")
        return

    lib, film = text.split(" ", 1)
    add_film_to_library(lib, film)
    await message.answer(f"✅ <b>{film}</b> додано в <b>{lib}</b>")

# ---------- /libraries ----------
@dp.message(Command("libraries"))
async def libraries(message: Message):
    libs = get_libraries()
    shown = False

    for lib, films in libs.items():
        if not films:
            continue

        shown = True
        kb = InlineKeyboardBuilder()

        for film in films:
            kb.button(
                text=f"🎬 {film}",
                callback_data=f"view:{lib}:{film}"
            )
            kb.button(
                text="🗑",
                callback_data=f"remove:{lib}:{film}"
            )

        kb.adjust(2)

        await message.answer(
            f"📂 <b>{lib}</b>",
            reply_markup=kb.as_markup()
        )

    if not shown:
        await message.answer("📭 Немає непорожніх бібліотек")

# ---------- CALLBACK library ----------
@dp.callback_query(lambda c: c.data.startswith("view:"))
async def view_film(callback: types.CallbackQuery):
    _, lib, film = callback.data.split(":", 2)
    await callback.answer(
        f"Бібліотека: {lib}\nФільм: {film}",
        show_alert=True
    )

@dp.callback_query(lambda c: c.data.startswith("remove:"))
async def remove_from_library_cb(callback: types.CallbackQuery):
    _, lib, film = callback.data.split(":", 2)
    remove_film_from_library(lib, film)
    await callback.message.edit_text(
        f"🗑 <b>{film}</b> видалено з <b>{lib}</b>"
    )
    await callback.answer()

# ---------- MAIN ----------
async def main():
    bot = Bot(
        TOKEN_BOT,
        default=DefaultBotProperties(parse_mode="HTML")
    )
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.types import Message
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter, Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import TOKEN_BOT
from commands import BOT_COMMANDS
from data import get_films, add_film, delete_film
from data import create_library, get_libraries, add_film_to_library, remove_film_from_library

# -------- FSM для додавання фільмів --------
class FilmForm(StatesGroup):
    name = State()
    description = State()
    rating = State()
    genre = State()
    actors = State()
    poster = State()

dp = Dispatcher()

# ---------- /start ----------
@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "🎬 Привіт! Команди:\n"
        "/films - перегляд всіх фільмів\n"
        "/libraries - перегляд бібліотек\n"
        "/create_library <назва> - створити бібліотеку\n"
        "/add_to_library <бібліотека> <фільм> - додати фільм\n"
        "/remove_from_library <бібліотека> <фільм> - видалити фільм\n"
        "/create_film - додати новий фільм"
    )

# ---------- /films ----------
@dp.message(Command("films"))
async def films(message: Message):
    films_list = get_films()
    if not films_list:
        await message.answer("📭 Список фільмів порожній")
        return

    for i, film in enumerate(films_list, start=1):
        text = (
            f"<b>{i}. {film['name']}</b>\n"
            f"📖 {film['description']}\n"
            f"⭐ Рейтинг: {film['rating']}\n"
            f"🎭 Жанр: {film['genre']}\n"
            f"👥 Актори: {', '.join(film['actors'])}\n"
        )

        kb = InlineKeyboardBuilder()
        kb.button(text="🗑 Видалити", callback_data=f"delete_film:{film['name']}")
        kb.adjust(1)
        await message.answer(text, reply_markup=kb.as_markup())

# ---------- FSM для створення фільму ----------
@dp.message(Command("create_film"))
async def create_start(message: Message, state: FSMContext):
    await message.answer("Введи назву фільму:")
    await state.set_state(FilmForm.name)

@dp.message(StateFilter(FilmForm.name))
async def film_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Опис:")
    await state.set_state(FilmForm.description)

@dp.message(StateFilter(FilmForm.description))
async def film_desc(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("Рейтинг:")
    await state.set_state(FilmForm.rating)

@dp.message(StateFilter(FilmForm.rating))
async def film_rating(message: Message, state: FSMContext):
    await state.update_data(rating=float(message.text))
    await message.answer("Жанр:")
    await state.set_state(FilmForm.genre)

@dp.message(StateFilter(FilmForm.genre))
async def film_genre(message: Message, state: FSMContext):
    await state.update_data(genre=message.text)
    await message.answer("Актори (через кому):")
    await state.set_state(FilmForm.actors)

@dp.message(StateFilter(FilmForm.actors))
async def film_actors(message: Message, state: FSMContext):
    await state.update_data(actors=[a.strip() for a in message.text.split(",")])
    await message.answer("Постер (URL або текст):")
    await state.set_state(FilmForm.poster)

@dp.message(StateFilter(FilmForm.poster))
async def film_poster(message: Message, state: FSMContext):
    data = await state.get_data()
    data["poster"] = message.text
    add_film(data)
    await message.answer("✅ Фільм додано")
    await state.clear()

# ---------- CALLBACK для видалення фільму ----------
@dp.callback_query(lambda c: c.data.startswith("delete_film:"))
async def delete_film_callback(callback: types.CallbackQuery):
    name = callback.data.split("delete_film:")[1]
    delete_film(name)
    await callback.message.edit_text(f"🗑 Фільм '{name}' видалено")
    await callback.answer()

# ---------- /create_library ----------
@dp.message(Command("create_library"))
async def cmd_create_library(message: Message):
    args = message.text.replace("/create_library", "").strip()
    if not args:
        await message.answer("Вкажи назву бібліотеки після команди")
        return
    create_library(args)
    await message.answer(f"📁 Бібліотеку '{args}' створено")

# ---------- /libraries ----------
@dp.message(Command("libraries"))
async def cmd_libraries(message: Message):
    libs = get_libraries()
    if not libs:
        await message.answer("📭 Бібліотеки порожні")
        return

    for lib, films in libs.items():
        if not films:
            continue
        text = f"📂 <b>{lib}</b>:"
        kb = InlineKeyboardBuilder()
        for film in films:
            kb.button(text=film, callback_data=f"view_film:{lib}:{film}")
            kb.button(text="🗑", callback_data=f"remove_lib_film:{lib}:{film}")
        kb.adjust(2)  # 2 кнопки в рядку
        await message.answer(text, reply_markup=kb.as_markup())

# ---------- /add_to_library ----------
@dp.message(Command("add_to_library"))
async def cmd_add_to_library(message: Message):
    parts = message.text.replace("/add_to_library", "").strip().split(" ", 1)
    if len(parts) != 2:
        await message.answer("Використання: /add_to_library <бібліотека> <фільм>")
        return
    lib, film = parts
    add_film_to_library(lib, film)
    await message.answer(f"✅ Фільм '{film}' додано в бібліотеку '{lib}'")

# ---------- /remove_from_library ----------
@dp.message(Command("remove_from_library"))
async def cmd_remove_from_library(message: Message):
    parts = message.text.replace("/remove_from_library", "").strip().split(" ", 1)
    if len(parts) != 2:
        await message.answer("Використання: /remove_from_library <бібліотека> <фільм>")
        return
    lib, film = parts
    remove_film_from_library(lib, film)
    await message.answer(f"🗑 Фільм '{film}' видалено з бібліотеки '{lib}'")

# ---------- CALLBACK для перегляду та видалення у бібліотеках ----------
@dp.callback_query(lambda c: c.data.startswith("view_film:"))
async def view_film_callback(callback: types.CallbackQuery):
    _, lib, film = callback.data.split(":", 2)
    await callback.answer(f"Бібліотека: {lib}\nФільм: {film}", show_alert=True)

@dp.callback_query(lambda c: c.data.startswith("remove_lib_film:"))
async def remove_lib_film_callback(callback: types.CallbackQuery):
    _, lib, film = callback.data.split(":", 2)
    remove_film_from_library(lib, film)
    await callback.message.edit_text(f"🗑 Фільм '{film}' видалено з бібліотеки '{lib}'")
    await callback.answer()

# ---------- MAIN ----------
async def main():
    bot = Bot(TOKEN_BOT)
    await bot.set_my_commands(BOT_COMMANDS)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

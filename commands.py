from aiogram.filters import Command
from aiogram.types import BotCommand

START = Command("start")
FILMS = Command("films")
CREATE_FILM = Command("create_film")

CREATE_LIBRARY = Command("create_library")
LIBRARIES = Command("libraries")
ADD_TO_LIBRARY = Command("add_to_library")

BOT_COMMANDS = [
    BotCommand(command="start", description="Почати роботу"),
    BotCommand(command="films", description="Список фільмів"),
    BotCommand(command="create_film", description="Додати фільм"),
    BotCommand(command="libraries", description="Бібліотеки"),
    BotCommand(command="create_library", description="Створити бібліотеку"),
    BotCommand(command="add_to_library", description="Додати фільм у бібліотеку"),
]
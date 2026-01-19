from aiogram.filters import Command
from aiogram.types import BotCommand

START = Command("start")
FILMS = Command("films")
CREATE_FILM = Command("create_film")
DELETE_FILM = Command("delete_movie")

CREATE_LIBRARY = Command("create_library")
LIBRARIES = Command("libraries")
ADD_TO_LIBRARY = Command("add_to_library")
REMOVE_FROM_LIBRARY = Command("remove_from_library")

BOT_COMMANDS = [
    BotCommand(command="start", description="Почати роботу"),
    BotCommand(command="films", description="Список фільмів"),
    BotCommand(command="create_film", description="Додати фільм"),
    BotCommand(command="delete_movie", description="Видалити фільм"),
    BotCommand(command="libraries", description="Бібліотеки"),
    BotCommand(command="create_library", description="Створити бібліотеку"),
    BotCommand(command="add_to_library", description="Додати фільм у бібліотеку"),
    BotCommand(command="remove_from_library", description="Видалити фільм з бібліотеки"),
]
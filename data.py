import json
import os

FILMS_FILE = "films.json"
LIBRARIES_FILE = "libraries.json"


# ---------- FILMS ----------
def get_films() -> list[dict]:
    if not os.path.exists(FILMS_FILE):
        return []
    with open(FILMS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def add_film(film: dict) -> None:
    films = get_films()
    films.append(film)
    with open(FILMS_FILE, "w", encoding="utf-8") as f:
        json.dump(films, f, indent=4, ensure_ascii=False)


def delete_film(name: str) -> None:
    films = [f for f in get_films() if f["name"] != name]
    with open(FILMS_FILE, "w", encoding="utf-8") as f:
        json.dump(films, f, indent=4, ensure_ascii=False)


# ---------- LIBRARIES ----------
def _load_libraries() -> dict:
    if not os.path.exists(LIBRARIES_FILE):
        return {}
    with open(LIBRARIES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_libraries(libs: dict) -> None:
    with open(LIBRARIES_FILE, "w", encoding="utf-8") as f:
        json.dump(libs, f, indent=4, ensure_ascii=False)


def create_library(name: str) -> None:
    libs = _load_libraries()
    libs.setdefault(name, [])
    _save_libraries(libs)


def get_libraries() -> dict:
    return _load_libraries()


def add_film_to_library(library: str, film_name: str) -> None:
    libs = _load_libraries()
    if library in libs and film_name not in libs[library]:
        libs[library].append(film_name)
        _save_libraries(libs)


def remove_film_from_library(library: str, film_name: str) -> None:
    libs = _load_libraries()
    if library in libs and film_name in libs[library]:
        libs[library].remove(film_name)
        _save_libraries(libs)

"""<<interface>> ХранилищеПостов и его реализация БДХранилищеПостов (sqlite3)."""
from __future__ import annotations

import sqlite3
from abc import ABC, abstractmethod
from datetime import date, datetime
from typing import Callable, Dict, List, Optional

from entities import Изображение, Пост, СтатусПоста


class ХранилищеПостов(ABC):
    """<<interface>> ХранилищеПостов: сохранить, обновитьСтатус, найти.

    Методы загрузить и удалить добавлены из диаграммы последовательности и сценария
    «Редактор удаляет опубликованный пост».
    """

    @abstractmethod
    def сохранить(self, пост: Пост) -> None: ...

    @abstractmethod
    def обновитьСтатус(self, пост: Пост, статус: СтатусПоста) -> None: ...

    @abstractmethod
    def найти(self, критерии: Dict) -> List[Пост]: ...

    @abstractmethod
    def загрузить(self, идПоста: int) -> Optional[Пост]: ...

    @abstractmethod
    def удалить(self, пост: Пост) -> None: ...


_СХЕМА = """
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    blog_id INTEGER NOT NULL,
    author_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    status TEXT NOT NULL,
    reason TEXT,
    created TEXT NOT NULL,
    published TEXT
);
CREATE TABLE IF NOT EXISTS images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    path TEXT NOT NULL
);
"""


class БДХранилищеПостов(ХранилищеПостов):
    """Хранит посты в sqlite3. Блоги и авторов восстанавливает через переданные функции."""

    def __init__(self, путь: str,
                 блогПоId: Callable[[int], object],
                 пользовательПоId: Callable[[int], object]):
        self._соединение = sqlite3.connect(путь)
        self._соединение.row_factory = sqlite3.Row
        self._соединение.execute("PRAGMA foreign_keys = ON")
        self._соединение.executescript(_СХЕМА)
        self._блогПоId = блогПоId
        self._пользовательПоId = пользовательПоId

    # ---- ХранилищеПостов -------------------------------------------------
    def сохранить(self, пост: Пост) -> None:
        поля = (пост.блог.id, пост.автор.id, пост.заголовок, пост.содержание,
                пост.статус.name, пост.причинаОтклонения,
                пост.датаСоздания.isoformat(),
                пост.датаПубликации.isoformat() if пост.датаПубликации else None)
        с = self._соединение
        if пост.id is None:
            курсор = с.execute(
                "INSERT INTO posts (blog_id, author_id, title, content, status, reason, created, published)"
                " VALUES (?,?,?,?,?,?,?,?)", поля)
            пост.id = курсор.lastrowid
        else:
            с.execute(
                "UPDATE posts SET blog_id=?, author_id=?, title=?, content=?, status=?, reason=?,"
                " created=?, published=? WHERE id=?", поля + (пост.id,))
        с.execute("DELETE FROM images WHERE post_id=?", (пост.id,))
        for изображение in пост.изображения:
            курсор = с.execute("INSERT INTO images (post_id, path) VALUES (?,?)",
                               (пост.id, изображение.путь))
            изображение.id = курсор.lastrowid
        с.commit()

    def обновитьСтатус(self, пост: Пост, статус: СтатусПоста) -> None:
        self._соединение.execute(
            "UPDATE posts SET status=?, reason=?, published=? WHERE id=?",
            (статус.name, пост.причинаОтклонения,
             пост.датаПубликации.isoformat() if пост.датаПубликации else None, пост.id))
        self._соединение.commit()

    def загрузить(self, идПоста: int) -> Optional[Пост]:
        строка = self._соединение.execute("SELECT * FROM posts WHERE id=?", (идПоста,)).fetchone()
        return self._восстановить(строка) if строка else None

    def удалить(self, пост: Пост) -> None:
        self._соединение.execute("DELETE FROM posts WHERE id=?", (пост.id,))
        self._соединение.commit()

    def найти(self, критерии: Dict) -> List[Пост]:
        """Критерии: статус, блог, автор, слова (str), дата_с / дата_по (date)."""
        условия, параметры = [], []
        if критерии.get("статус"):
            условия.append("status=?")
            параметры.append(критерии["статус"].name)
        if критерии.get("блог"):
            условия.append("blog_id=?")
            параметры.append(критерии["блог"].id)
        if критерии.get("автор"):
            условия.append("author_id=?")
            параметры.append(критерии["автор"].id)
        запрос = "SELECT * FROM posts"
        if условия:
            запрос += " WHERE " + " AND ".join(условия)
        строки = self._соединение.execute(запрос, параметры).fetchall()
        посты = [self._восстановить(с) for с in строки]

        слова = [с.casefold() for с in (критерии.get("слова") or "").split()]
        дата_с, дата_по = критерии.get("дата_с"), критерии.get("дата_по")

        def подходит(п: Пост) -> bool:
            текст = f"{п.заголовок} {п.содержание}".casefold()
            if any(с not in текст for с in слова):
                return False
            день = (п.датаПубликации or п.датаСоздания).date()
            return not ((дата_с and день < дата_с) or (дата_по and день > дата_по))

        посты = [п for п in посты if подходит(п)]
        посты.sort(key=lambda п: п.датаПубликации or п.датаСоздания, reverse=True)
        return посты

    # ---- служебное -------------------------------------------------------
    def _восстановить(self, с: sqlite3.Row) -> Пост:
        изображения = [Изображение(и["id"], и["path"]) for и in
                       self._соединение.execute("SELECT * FROM images WHERE post_id=? ORDER BY id", (с["id"],))]
        пост = Пост(с["id"], self._блогПоId(с["blog_id"]), self._пользовательПоId(с["author_id"]),
                    с["title"], с["content"], изображения)
        пост.статус = СтатусПоста[с["status"]]
        пост.причинаОтклонения = с["reason"]
        пост.датаСоздания = datetime.fromisoformat(с["created"])
        пост.датаПубликации = datetime.fromisoformat(с["published"]) if с["published"] else None
        return пост

    def закрыть(self) -> None:
        self._соединение.close()

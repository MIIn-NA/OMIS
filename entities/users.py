"""Сущности «Пользователь» и его наследники (базовая диаграмма классов)."""
from __future__ import annotations

import hashlib
import hmac
import os
from typing import Optional


def хэшировать(пароль: str, соль: Optional[str] = None) -> str:
    """Возвращает строку «соль$хэш»; пароли в открытом виде не хранятся."""
    соль = соль or os.urandom(8).hex()
    хэш = hashlib.pbkdf2_hmac("sha256", пароль.encode("utf-8"), соль.encode("utf-8"), 20_000).hex()
    return f"{соль}${хэш}"


class Пользователь:
    """<<entity>> Пользователь (абстрактный): id, логин, хэшПароля, имя."""

    роль = "Пользователь"

    def __init__(self, id: int, логин: str, хэшПароля: str, имя: str):
        if type(self) is Пользователь:
            raise TypeError("Пользователь — абстрактный класс")
        self.id = id
        self.логин = логин
        self.хэшПароля = хэшПароля
        self.имя = имя

    @classmethod
    def создать(cls, id: int, логин: str, пароль: str, имя: str) -> "Пользователь":
        return cls(id, логин, хэшировать(пароль), имя)

    def проверитьПароль(self, пароль: str) -> bool:
        соль, _, _ = self.хэшПароля.partition("$")
        return hmac.compare_digest(хэшировать(пароль, соль), self.хэшПароля)

    def __repr__(self) -> str:
        return f"{self.роль}({self.имя})"


class Читатель(Пользователь):
    роль = "Читатель"


class Автор(Пользователь):
    роль = "Автор"


class Редактор(Пользователь):
    роль = "Редактор"


class Администратор(Пользователь):
    роль = "Администратор"

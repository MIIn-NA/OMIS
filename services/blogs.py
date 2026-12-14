"""КонтроллерБлогов."""
from __future__ import annotations

from typing import List, Optional

from entities import Блог, Назначение, Пользователь


class КонтроллерБлогов:
    """<<control>> КонтроллерБлогов: создать, удалить, изменитьНастройки, назначить."""

    def __init__(self):
        self._блоги: List[Блог] = []
        self._назначения: List[Назначение] = []
        self._следующийId = 1

    def создать(self, название: str, описание: str = "") -> Блог:
        название = (название or "").strip()
        if not название:
            raise ValueError("Укажите название блога")
        if any(б.название.casefold() == название.casefold() for б in self._блоги):
            raise ValueError("Блог с таким названием уже существует")
        блог = Блог(self._следующийId, название, (описание or "").strip())
        self._следующийId += 1
        self._блоги.append(блог)
        return блог

    def удалить(self, блог: Блог) -> None:
        if блог not in self._блоги:
            raise ValueError("Блог не найден")
        self._блоги.remove(блог)
        self._назначения = [н for н in self._назначения if н.блог is not блог]

    def изменитьНастройки(self, блог: Блог, настройки: Optional[str] = None) -> Блог:
        if блог not in self._блоги:
            raise ValueError("Блог не найден")
        if настройки is not None:
            блог.настройки = настройки
        return блог

    def назначить(self, пользователь: Пользователь, блог: Блог, роль: str) -> Назначение:
        if роль not in Назначение.РОЛИ:
            raise ValueError(f"Роль в блоге должна быть одной из: {', '.join(Назначение.РОЛИ)}")
        if блог not in self._блоги:
            raise ValueError("Блог не найден")
        for н in self._назначения:
            if н.пользователь is пользователь and н.блог is блог and н.роль == роль:
                return н  # повторное назначение ничего не меняет
        назначение = Назначение(пользователь, блог, роль)
        self._назначения.append(назначение)
        return назначение

    # ---- дополнения к модели (нужны макетам окон 2, 4, 6, 6а) -----------
    def блоги(self) -> List[Блог]:
        return list(self._блоги)

    def блогПоId(self, id: int) -> Optional[Блог]:
        return next((б for б in self._блоги if б.id == id), None)

    def назначения(self, блог: Optional[Блог] = None, роль: Optional[str] = None) -> List[Назначение]:
        return [н for н in self._назначения
                if (блог is None or н.блог is блог) and (роль is None or н.роль == роль)]

    def блогиПользователя(self, пользователь: Пользователь, роль: str) -> List[Блог]:
        return [н.блог for н in self._назначения if н.пользователь is пользователь and н.роль == роль]

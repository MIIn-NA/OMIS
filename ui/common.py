"""Общие элементы оформления окон."""
from __future__ import annotations

import tkinter as tk
from datetime import date, datetime
from tkinter import ttk
from typing import Optional

ТЁМНЫЙ = "#2a3342"
АКЦЕНТ = "#2f6fde"
ОПАСНЫЙ = "#c0392b"
СЕРЫЙ = "#6b7280"
ФОН_КАРТОЧКИ = "#f3f4f6"
ФОН_ОШИБКИ = "#fbe9e7"
ШРИФТ = ("Segoe UI", 10)
ШРИФТ_ЖИРНЫЙ = ("Segoe UI", 10, "bold")
ШРИФТ_ЗАГОЛОВКА = ("Segoe UI", 15, "bold")


def форматДаты(значение: Optional[datetime]) -> str:
    return значение.strftime("%d.%m.%Y") if значение else "—"


def разобратьДату(текст: str) -> Optional[date]:
    """«дд.мм.гггг» → date; пустая строка → None; иначе ValueError."""
    текст = (текст or "").strip()
    if not текст:
        return None
    try:
        return datetime.strptime(текст, "%d.%m.%Y").date()
    except ValueError:
        raise ValueError(f"Дата «{текст}» должна быть в формате дд.мм.гггг")


def звёзды(оценка: Optional[float]) -> str:
    if оценка is None:
        return "нет оценок"
    целых = int(round(оценка))
    return "★" * целых + "☆" * (5 - целых) + f"  ({оценка:.1f})".replace(".", ",")


class ПрокручиваемыйФрейм(tk.Frame):
    """Вертикально прокручиваемая область; виджеты кладутся в .содержимое."""

    def __init__(self, родитель):
        super().__init__(родитель)
        self._холст = tk.Canvas(self, highlightthickness=0)
        self._полоса = ttk.Scrollbar(self, orient="vertical", command=self._холст.yview)
        self.содержимое = tk.Frame(self._холст)
        self.содержимое.bind(
            "<Configure>", lambda _e: self._холст.configure(scrollregion=self._холст.bbox("all")))
        self._окно = self._холст.create_window((0, 0), window=self.содержимое, anchor="nw")
        self._холст.bind("<Configure>", lambda e: self._холст.itemconfigure(self._окно, width=e.width))
        self._холст.configure(yscrollcommand=self._полоса.set)
        self._холст.pack(side="left", fill="both", expand=True)
        self._полоса.pack(side="right", fill="y")

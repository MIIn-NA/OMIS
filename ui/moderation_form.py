"""Окно 5. ФормаМодерации."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import List, Optional

from entities import Пост
from .common import СЕРЫЙ, ШРИФТ, ШРИФТ_ЖИРНЫЙ, ШРИФТ_ЗАГОЛОВКА, форматДаты


class ФормаМодерации(tk.Frame):
    """<<UI>> ФормаМодерации: показатьЧерновик(), вынестиРешение(решение, причина)."""

    def __init__(self, окно):
        super().__init__(окно.контейнер, padx=16, pady=14)
        self._окно = окно
        self._очередь: List[Пост] = []
        self._текущий: Optional[Пост] = None

        левая = tk.Frame(self)
        левая.pack(side="left", fill="y", padx=(0, 16))
        self._заголовокОчереди = tk.Label(левая, font=ШРИФТ_ЖИРНЫЙ, anchor="w")
        self._заголовокОчереди.pack(fill="x", pady=(0, 6))
        self._список = tk.Listbox(левая, width=38, activestyle="none", exportselection=False, font=ШРИФТ)
        self._список.pack(fill="y", expand=True)
        self._список.bind("<<ListboxSelect>>", self._приВыборе)

        правая = tk.Frame(self, bd=1, relief="solid", padx=14, pady=12)
        правая.pack(side="left", fill="both", expand=True)
        self._название = tk.Label(правая, font=ШРИФТ_ЗАГОЛОВКА, anchor="w", wraplength=700, justify="left")
        self._название.pack(fill="x")
        self._мета = tk.Label(правая, fg=СЕРЫЙ, anchor="w", font=ШРИФТ)
        self._мета.pack(fill="x", pady=(0, 6))
        self._содержание = tk.Text(правая, height=9, wrap="word", state="disabled", font=("Segoe UI", 11))
        self._содержание.pack(fill="x")
        self._картинки = tk.Label(правая, fg=СЕРЫЙ, anchor="w", font=ШРИФТ)
        self._картинки.pack(fill="x", pady=4)

        tk.Label(правая, text="Решение", font=ШРИФТ_ЖИРНЫЙ, anchor="w").pack(fill="x", pady=(10, 2))
        self._решение = tk.StringVar(value="одобрить")
        варианты = tk.Frame(правая)
        варианты.pack(fill="x")
        ttk.Radiobutton(варианты, text="Одобрить", value="одобрить", variable=self._решение,
                        command=self._обновитьКнопку).pack(side="left")
        ttk.Radiobutton(варианты, text="Отклонить", value="отклонить", variable=self._решение,
                        command=self._обновитьКнопку).pack(side="left", padx=20)
        tk.Label(правая, text="Причина", fg=СЕРЫЙ, anchor="w", font=ШРИФТ).pack(fill="x", pady=(8, 0))
        self._причина = tk.Text(правая, height=4, wrap="word", font=ШРИФТ)
        self._причина.pack(fill="x")
        self._причина.bind("<KeyRelease>", lambda _e: self._обновитьКнопку())
        низ = tk.Frame(правая, pady=10)
        низ.pack(fill="x")
        self._кнопка = ttk.Button(низ, text="Вынести решение",
                                  command=lambda: self.вынестиРешение(self._решение.get(), self._причина.get("1.0", "end")))
        self._кнопка.pack(side="left")
        tk.Label(низ, text="Без причины кнопка недоступна при «Отклонить»", fg=СЕРЫЙ, font=("Segoe UI", 9)
                 ).pack(side="left", padx=12)
        self._загрузитьОчередь()

    # ---- методы из модели -------------------------------------------------
    def показатьЧерновик(self) -> Optional[Пост]:
        пост = self._текущий
        self._название.configure(text=пост.заголовок if пост else "Очередь модерации пуста")
        self._мета.configure(text=(f"Блог «{пост.блог.название}»  ·  {пост.автор.имя}  ·  "
                                   f"создан {форматДаты(пост.датаСоздания)}") if пост else "")
        self._содержание.configure(state="normal")
        self._содержание.delete("1.0", "end")
        if пост:
            self._содержание.insert("1.0", пост.содержание)
        self._содержание.configure(state="disabled")
        self._картинки.configure(
            text=("Изображения: " + ", ".join(и.имяФайла for и in пост.изображения)) if пост and пост.изображения else "")
        self._причина.delete("1.0", "end")
        self._решение.set("одобрить")
        self._обновитьКнопку()
        return пост

    def вынестиРешение(self, решение: str, причина: str) -> bool:
        if self._текущий is None:
            return False
        if not self._окно.решитьПоМодерации(self._текущий, решение, причина):
            return False
        self._загрузитьОчередь()
        if not self._очередь:  # [очередь пуста] → переход в окно «Лента»
            self._окно.перейти("вынести_решение_очередь_пуста")
        return True

    # ---- служебное --------------------------------------------------------
    def _загрузитьОчередь(self) -> None:
        self._очередь = self._окно.модерация.очередь()
        self._заголовокОчереди.configure(text=f"Черновики на модерации ({len(self._очередь)})")
        self._список.delete(0, "end")
        for пост in self._очередь:
            self._список.insert("end", f"{пост.заголовок}  ·  {пост.автор.имя}")
        self._текущий = self._очередь[0] if self._очередь else None
        if self._текущий:
            self._список.selection_set(0)
        self.показатьЧерновик()

    def _приВыборе(self, _событие=None) -> None:
        выбор = self._список.curselection()
        if выбор:
            self._текущий = self._очередь[выбор[0]]
            self.показатьЧерновик()

    def _обновитьКнопку(self) -> None:
        нужнаПричина = self._решение.get() == "отклонить"
        достаточно = bool(self._текущий) and (not нужнаПричина or bool(self._причина.get("1.0", "end").strip()))
        self._кнопка.configure(state="normal" if достаточно else "disabled")

"""Окно 4. ФормаПоста (создание, доработка и редактирование поста)."""
from __future__ import annotations

import os
import tkinter as tk
from tkinter import filedialog, ttk
from typing import List, Optional

from entities import Пост, СтатусПоста
from .common import (ФОН_ОШИБКИ, ОПАСНЫЙ, СЕРЫЙ, ШРИФТ, ШРИФТ_ЖИРНЫЙ)

_ТИПЫ_ФАЙЛОВ = [("Изображения", "*.png *.jpg *.jpeg *.gif")]


class ФормаПоста(tk.Frame):
    """<<UI>> ФормаПоста: заполнитьПост(заголовок, текст, изображения).

    Автор: создание поста и доработка отклонённого.
    Редактор: правка уже опубликованного поста (кнопки «Сохранить изменения» / «Отмена»).
    """

    def __init__(self, окно, редактируемыйПост: Optional[Пост] = None):
        super().__init__(окно.контейнер, padx=20, pady=14)
        self._окно = окно
        self._пост: Optional[Пост] = редактируемыйПост
        self._правкаОпубликованного = bool(редактируемыйПост and редактируемыйПост.статус is СтатусПоста.ОПУБЛИКОВАН)
        self._изображения: List[str] = []

        # --- шапка: блог, статус, выбор своего поста ---
        верх = tk.Frame(self)
        верх.pack(fill="x")
        tk.Label(верх, text="Блог", fg=СЕРЫЙ, font=ШРИФТ).grid(row=0, column=0, sticky="w")
        self._блоги = {}
        if self._правкаОпубликованного:
            self._блоги = {редактируемыйПост.блог.название: редактируемыйПост.блог}
        else:
            self._блоги = {б.название: б for б in окно.блоги.блогиПользователя(окно.пользователь, "Автор")}
        self._блог = ttk.Combobox(верх, values=list(self._блоги), state="readonly", width=34)
        self._блог.grid(row=1, column=0, sticky="w", pady=(2, 8))
        tk.Label(верх, text="Статус", fg=СЕРЫЙ, font=ШРИФТ).grid(row=0, column=1, sticky="w", padx=24)
        self._статус = tk.Label(верх, text="Новый пост", font=ШРИФТ_ЖИРНЫЙ)
        self._статус.grid(row=1, column=1, sticky="w", padx=24)

        if not self._правкаОпубликованного:
            tk.Label(верх, text="Мои черновики и отклонённые", fg=СЕРЫЙ, font=ШРИФТ).grid(
                row=0, column=2, sticky="w", padx=24)
            self._мои = {f"{п.заголовок} [{п.статус.value}]": п for п in окно.посты.постыАвтора(окно.пользователь)}
            self._выборМоего = ttk.Combobox(верх, values=list(self._мои), state="readonly", width=40)
            self._выборМоего.grid(row=1, column=2, sticky="w", padx=24)
            self._выборМоего.bind("<<ComboboxSelected>>", self._загрузитьВыбранный)

        tk.Label(self, text="Заголовок", fg=СЕРЫЙ, font=ШРИФТ, anchor="w").pack(fill="x")
        self._заголовок = ttk.Entry(self)
        self._заголовок.pack(fill="x", pady=(2, 10), ipady=3)
        tk.Label(self, text="Содержание", fg=СЕРЫЙ, font=ШРИФТ, anchor="w").pack(fill="x")
        self._текст = tk.Text(self, height=10, wrap="word", font=("Segoe UI", 11))
        self._текст.pack(fill="x", pady=(2, 10))

        # --- изображения и причина отклонения ---
        середина = tk.Frame(self)
        середина.pack(fill="x")
        левая = tk.Frame(середина)
        левая.pack(side="left", fill="x", expand=True)
        tk.Label(левая, text="Изображения", fg=СЕРЫЙ, font=ШРИФТ, anchor="w").pack(fill="x")
        self._списокФайлов = tk.Listbox(левая, height=4)
        self._списокФайлов.pack(fill="x", pady=2)
        кнопки = tk.Frame(левая)
        кнопки.pack(fill="x")
        ttk.Button(кнопки, text="+ Прикрепить", command=self.прикрепитьИзображение).pack(side="left")
        ttk.Button(кнопки, text="Убрать выбранное", command=self._убратьИзображение).pack(side="left", padx=6)
        if self._правкаОпубликованного:
            левая.pack_forget()  # у опубликованного поста редактор правит только текст

        self._причина = tk.Label(середина, text="", fg=ОПАСНЫЙ, bg=ФОН_ОШИБКИ, justify="left", anchor="nw",
                                 wraplength=440, padx=10, pady=8, font=ШРИФТ)

        # --- кнопки действий ---
        действия = tk.Frame(self, pady=18)
        действия.pack(fill="x", side="bottom")
        if self._правкаОпубликованного:
            ttk.Button(действия, text="Сохранить изменения", command=self._сохранитьИзменения).pack(side="left")
        else:
            ttk.Button(действия, text="Сохранить черновик", command=self._сохранить).pack(side="left")
            ttk.Button(действия, text="Отправить на модерацию", command=self._отправить).pack(side="left", padx=8)
        ttk.Button(действия, text="Отмена", command=lambda: окно.перейти("отмена")).pack(side="left")

        if редактируемыйПост:
            self._показатьПост(редактируемыйПост)
        elif self._блоги:
            self._блог.current(0)

    # ---- методы из модели -------------------------------------------------
    def заполнитьПост(self, заголовок: str, текст: str, изображения: List[str]) -> None:
        self._заголовок.delete(0, "end")
        self._заголовок.insert(0, заголовок)
        self._текст.delete("1.0", "end")
        self._текст.insert("1.0", текст)
        self._изображения = list(изображения)
        self._списокФайлов.delete(0, "end")
        for путь in self._изображения:
            self._списокФайлов.insert("end", os.path.basename(путь))

    # ---- обработчики ------------------------------------------------------
    def прикрепитьИзображение(self) -> None:
        путь = filedialog.askopenfilename(title="Прикрепить изображение", filetypes=_ТИПЫ_ФАЙЛОВ)
        if not путь:
            return
        try:
            self._окно.посты.проверитьФормат(путь)
        except ValueError as ошибка:
            self._окно.показатьОшибку(str(ошибка))
            return
        self._изображения.append(путь)
        self._списокФайлов.insert("end", os.path.basename(путь))

    def _убратьИзображение(self) -> None:
        выбор = self._списокФайлов.curselection()
        if выбор:
            индекс = выбор[0]
            self._списокФайлов.delete(индекс)
            del self._изображения[индекс]

    def _загрузитьВыбранный(self, _событие=None) -> None:
        пост = self._мои.get(self._выборМоего.get())
        if пост:
            self._пост = пост
            self._показатьПост(пост)

    def _показатьПост(self, пост: Пост) -> None:
        self.заполнитьПост(пост.заголовок, пост.содержание, [и.путь for и in пост.изображения])
        self._блог.set(пост.блог.название)
        self._статус.configure(text=пост.статус.value,
                               fg=ОПАСНЫЙ if пост.статус is СтатусПоста.ОТКЛОНЁН else "black")
        if пост.статус is СтатусПоста.ОТКЛОНЁН and пост.причинаОтклонения:
            self._причина.configure(text=f"Причина отклонения (от редактора)\n\n{пост.причинаОтклонения}")
            self._причина.pack(side="right", fill="both", expand=True, padx=(20, 0))
        else:
            self._причина.pack_forget()

    def _данные(self) -> Optional[dict]:
        блог = self._блоги.get(self._блог.get())
        if блог is None:
            self._окно.показатьОшибку("Выберите блог. Если список пуст — вас ещё не назначили автором ни в один блог.")
            return None
        return {"id": self._пост.id if self._пост else None, "блог": блог, "автор": self._окно.пользователь,
                "заголовок": self._заголовок.get(), "текст": self._текст.get("1.0", "end"),
                "изображения": list(self._изображения)}

    def _сохранить(self) -> Optional[Пост]:
        данные = self._данные()
        if данные is None:
            return None
        пост = self._окно.сохранитьЧерновик(данные)
        if пост is not None:
            self._пост = пост
            self._показатьПост(пост)
        return пост

    def _отправить(self) -> None:
        пост = self._сохранить()
        if пост is not None:
            self._окно.отправитьНаМодерацию(пост)

    def _сохранитьИзменения(self) -> None:
        self._окно.изменитьПост(self._пост, self._заголовок.get(), self._текст.get("1.0", "end"))

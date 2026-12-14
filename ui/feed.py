"""Окна 2 и 3: ЛентаПостов (список постов и просмотр одного поста)."""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import List

from entities import Пост
from .common import (ОПАСНЫЙ, СЕРЫЙ, ФОН_КАРТОЧКИ, ШРИФТ, ШРИФТ_ЖИРНЫЙ, ШРИФТ_ЗАГОЛОВКА,
                     ПрокручиваемыйФрейм, звёзды, разобратьДату, форматДаты)

ВСЕ_БЛОГИ = "Все блоги"


class ЛентаПостов(tk.Frame):
    """<<UI>> ЛентаПостов: показатьПосты(), оставитьКомментарий(текст), поставитьОценку(значение).

    Режим «лента» — окно 2, режим «пост» — окно 3 (тот же класс, как в макетах).
    """

    def __init__(self, окно, режим: str = "лента"):
        super().__init__(окно.контейнер)
        self._окно = окно
        self.режим = режим
        self.посты: List[Пост] = []
        if режим == "пост":
            self._построитьПросмотр(окно.выбранныйПост)
        else:
            self._построитьЛенту()

    # ================= окно 2: лента ==================================
    def _построитьЛенту(self) -> None:
        панель = tk.Frame(self, padx=16, pady=12)
        панель.pack(fill="x")
        self._блоги = {ВСЕ_БЛОГИ: None}
        self._блоги.update({б.название: б for б in self._окно.блоги.блоги()})

        for колонка, (подпись, ширина) in enumerate((("Поиск", 34), ("Блог", 22), ("Дата с", 12), ("Дата по", 12))):
            tk.Label(панель, text=подпись, fg=СЕРЫЙ, font=ШРИФТ).grid(row=0, column=колонка, sticky="w", padx=4)
        self._слова = ttk.Entry(панель, width=34)
        self._слова.grid(row=1, column=0, padx=4, sticky="we")
        self._блог = ttk.Combobox(панель, values=list(self._блоги), state="readonly", width=22)
        self._блог.set(ВСЕ_БЛОГИ)
        self._блог.grid(row=1, column=1, padx=4)
        self._датаС = ttk.Entry(панель, width=12)
        self._датаС.grid(row=1, column=2, padx=4)
        self._датаПо = ttk.Entry(панель, width=12)
        self._датаПо.grid(row=1, column=3, padx=4)
        ttk.Button(панель, text="Найти", command=self.показатьПосты).grid(row=1, column=4, padx=8)
        tk.Label(панель, text="дд.мм.гггг", fg=СЕРЫЙ, font=("Segoe UI", 8)).grid(row=2, column=2, columnspan=2)
        панель.columnconfigure(0, weight=1)
        self._слова.bind("<Return>", lambda _e: self.показатьПосты())

        self._итог = tk.Label(self, text="", fg=СЕРЫЙ, anchor="w", padx=20, font=ШРИФТ)
        self._итог.pack(fill="x")
        self._список = ПрокручиваемыйФрейм(self)
        self._список.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        self.показатьПосты()

    def показатьПосты(self) -> List[Пост]:
        try:
            с, по = разобратьДату(self._датаС.get()), разобратьДату(self._датаПо.get())
        except ValueError as ошибка:
            self._окно.показатьОшибку(str(ошибка))
            return self.посты
        дата = (с, по) if (с or по) else None
        self.посты = self._окно.поиск.найти(self._слова.get(), дата, self._блоги.get(self._блог.get()))

        for виджет in self._список.содержимое.winfo_children():
            виджет.destroy()
        for пост in self.посты:
            self._карточка(пост)
        self._итог.configure(text=f"Найдено постов: {len(self.посты)}")
        return self.посты

    def _карточка(self, пост: Пост) -> None:
        рамка = tk.Frame(self._список.содержимое, bd=1, relief="solid", padx=12, pady=10)
        рамка.pack(fill="x", pady=5, padx=4)
        текст = tk.Frame(рамка)
        текст.pack(side="left", fill="x", expand=True)
        tk.Label(текст, text=пост.заголовок, font=ШРИФТ_ЖИРНЫЙ, anchor="w").pack(fill="x")
        tk.Label(текст, fg=СЕРЫЙ, anchor="w", font=ШРИФТ,
                 text=f"Блог «{пост.блог.название}»  ·  {пост.автор.имя}  ·  {форматДаты(пост.датаПубликации)}"
                 ).pack(fill="x")
        фрагмент = пост.содержание if len(пост.содержание) < 140 else пост.содержание[:137] + "…"
        tk.Label(текст, text=фрагмент, anchor="w", justify="left", wraplength=800, font=ШРИФТ).pack(fill="x", pady=4)
        оценка = self._окно.взаимодействие.средняяОценка(пост)
        комментариев = len(self._окно.взаимодействие.комментарииПоста(пост))
        tk.Label(текст, fg=СЕРЫЙ, anchor="w", font=ШРИФТ,
                 text=f"★ {'—' if оценка is None else f'{оценка:.1f}'.replace('.', ',')}  ·  комментариев: {комментариев}"
                 ).pack(fill="x")
        ttk.Button(рамка, text="Открыть", command=lambda п=пост: self._окно.открытьПост(п)).pack(side="right")

    # ================= окно 3: просмотр поста ==========================
    def _построитьПросмотр(self, пост: Пост) -> None:
        self.пост = пост
        шапка = tk.Frame(self, padx=16, pady=10)
        шапка.pack(fill="x")
        ttk.Button(шапка, text="‹ К ленте", command=lambda: self._окно.перейти("к_ленте")).pack(anchor="w")
        строка = tk.Frame(шапка)
        строка.pack(fill="x", pady=(8, 0))
        tk.Label(строка, text=пост.заголовок, font=ШРИФТ_ЗАГОЛОВКА, anchor="w", wraplength=700,
                 justify="left").pack(side="left", fill="x", expand=True)
        if self._окно.естьПраво("редактирование публикаций"):  # кнопки видны только редактору
            ttk.Button(строка, text="Удалить", command=self._удалить).pack(side="right", padx=4)
            ttk.Button(строка, text="Редактировать",
                       command=lambda: self._окно.редактироватьОпубликованный(пост)).pack(side="right", padx=4)
        tk.Label(шапка, fg=СЕРЫЙ, anchor="w", font=ШРИФТ,
                 text=f"Блог «{пост.блог.название}»  ·  {пост.автор.имя}  ·  {форматДаты(пост.датаПубликации)}"
                 ).pack(fill="x")

        тело = tk.Frame(self, padx=16)
        тело.pack(fill="x")
        for изображение in пост.изображения:
            tk.Label(тело, text=f"[изображение: {изображение.имяФайла}]", bg=ФОН_КАРТОЧКИ, fg=СЕРЫЙ,
                     width=40, height=3).pack(anchor="w", pady=2)
        tk.Label(тело, text=пост.содержание, anchor="w", justify="left", wraplength=900,
                 font=("Segoe UI", 11)).pack(fill="x", pady=10)

        оценка = tk.Frame(self, padx=16)
        оценка.pack(fill="x", pady=6)
        self._оценкаМетка = tk.Label(оценка, font=ШРИФТ_ЖИРНЫЙ)
        self._оценкаМетка.pack(side="left")
        self._значение = ttk.Combobox(оценка, values=["1", "2", "3", "4", "5"], state="readonly", width=3)
        self._значение.set("5")
        self._значение.pack(side="left", padx=(16, 4))
        ttk.Button(оценка, text="Поставить оценку",
                   command=lambda: self.поставитьОценку(int(self._значение.get()))).pack(side="left")

        self._комментарии = tk.Frame(self, padx=16)
        self._комментарии.pack(fill="both", expand=True)
        поле = tk.Frame(self, padx=16, pady=10)
        поле.pack(fill="x", side="bottom")
        self._текстКомментария = ttk.Entry(поле)
        self._текстКомментария.pack(side="left", fill="x", expand=True, ipady=4)
        ttk.Button(поле, text="Отправить",
                   command=lambda: self.оставитьКомментарий(self._текстКомментария.get())).pack(side="left", padx=8)
        self._обновитьВзаимодействие()

    def _обновитьВзаимодействие(self) -> None:
        вз = self._окно.взаимодействие
        self._оценкаМетка.configure(text="Оценка:  " + звёзды(вз.средняяОценка(self.пост)))
        for виджет in self._комментарии.winfo_children():
            виджет.destroy()
        комментарии = вз.комментарииПоста(self.пост)
        tk.Label(self._комментарии, text=f"Комментарии ({len(комментарии)})", font=ШРИФТ_ЖИРНЫЙ,
                 anchor="w").pack(fill="x", pady=(8, 4))
        for к in комментарии:
            рамка = tk.Frame(self._комментарии, bg=ФОН_КАРТОЧКИ, padx=10, pady=6, bd=1, relief="solid")
            рамка.pack(fill="x", pady=3)
            tk.Label(рамка, text=f"{к.автор.имя}, {к.дата.strftime('%d.%m')}", font=ШРИФТ_ЖИРНЫЙ,
                     bg=ФОН_КАРТОЧКИ, anchor="w").pack(fill="x")
            tk.Label(рамка, text=к.текст, bg=ФОН_КАРТОЧКИ, anchor="w", justify="left", wraplength=900).pack(fill="x")

    def оставитьКомментарий(self, текст: str) -> None:
        if self._окно.оставитьКомментарий(self.пост, текст):
            self._текстКомментария.delete(0, "end")
            self._обновитьВзаимодействие()

    def поставитьОценку(self, значение: int) -> None:
        if self._окно.поставитьОценку(self.пост, значение):
            self._обновитьВзаимодействие()

    def _удалить(self) -> None:
        if messagebox.askyesno("Удаление поста", f"Удалить пост «{self.пост.заголовок}»?"):
            self._окно.удалитьПост(self.пост)

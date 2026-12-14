"""Окно 1. ФормаВхода."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .common import ФОН_ОШИБКИ, ОПАСНЫЙ, СЕРЫЙ, ШРИФТ, ШРИФТ_ЗАГОЛОВКА, ФОН_КАРТОЧКИ


class ФормаВхода(tk.Frame):
    """<<UI>> ФормаВхода: ввестиУчётныеДанные()."""

    def __init__(self, окно):
        super().__init__(окно.контейнер)
        self._окно = окно
        карточка = tk.Frame(self, bg=ФОН_КАРТОЧКИ, padx=40, pady=30, highlightbackground="#b8bcc8",
                            highlightthickness=1)
        карточка.place(relx=0.5, rely=0.42, anchor="center")
        tk.Label(карточка, text="Корпоративные блоги", font=ШРИФТ_ЗАГОЛОВКА, bg=ФОН_КАРТОЧКИ).pack()
        tk.Label(карточка, text="Войдите, используя учётную запись организации", fg=СЕРЫЙ,
                 bg=ФОН_КАРТОЧКИ, font=ШРИФТ).pack(pady=(4, 18))

        tk.Label(карточка, text="Логин", fg=СЕРЫЙ, bg=ФОН_КАРТОЧКИ, anchor="w", font=ШРИФТ).pack(fill="x")
        self._логин = ttk.Entry(карточка, width=36)
        self._логин.pack(fill="x", pady=(2, 12))
        tk.Label(карточка, text="Пароль", fg=СЕРЫЙ, bg=ФОН_КАРТОЧКИ, anchor="w", font=ШРИФТ).pack(fill="x")
        self._пароль = ttk.Entry(карточка, width=36, show="•")
        self._пароль.pack(fill="x", pady=(2, 12))

        # блок ошибки скрыт до неудачной попытки (макет окна 1)
        self._ошибка = tk.Label(карточка, text="", fg=ОПАСНЫЙ, bg=ФОН_ОШИБКИ, font=ШРИФТ,
                                wraplength=320, justify="left", padx=10, pady=8)
        self._кнопка = ttk.Button(карточка, text="Войти", command=self.ввестиУчётныеДанные)
        self._кнопка.pack(fill="x", pady=(6, 0), ipady=4)

        self._логин.focus_set()
        self._логин.bind("<Return>", lambda _e: self.ввестиУчётныеДанные())
        self._пароль.bind("<Return>", lambda _e: self.ввестиУчётныеДанные())

    def ввестиУчётныеДанные(self) -> None:
        self._окно.войти(self._логин.get(), self._пароль.get())

    def показатьОшибку(self, сообщение: str) -> None:
        self._ошибка.configure(text=сообщение)
        self._ошибка.pack(fill="x", pady=(0, 6), before=self._кнопка)
        self._пароль.delete(0, "end")

"""Окно 6. ПанельАдминистратора (вкладки «Блоги», «Назначения», «Доступ к разделам»)."""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from typing import Dict, Optional

from entities import Назначение
from services import РАЗДЕЛЫ
from .common import СЕРЫЙ, ШРИФТ, ШРИФТ_ЖИРНЫЙ


class ПанельАдминистратора(tk.Frame):
    """<<UI>> ПанельАдминистратора: создатьБлог(), удалитьБлог(), назначитьСотрудников()."""

    def __init__(self, окно):
        super().__init__(окно.контейнер, padx=16, pady=12)
        self._окно = окно
        self._вкладки = ttk.Notebook(self)
        self._вкладки.pack(fill="both", expand=True)
        self._вкладкаБлоги = tk.Frame(self._вкладки, padx=12, pady=12)
        self._вкладкаНазначения = tk.Frame(self._вкладки, padx=12, pady=12)
        self._вкладкаДоступ = tk.Frame(self._вкладки, padx=12, pady=12)
        self._вкладки.add(self._вкладкаБлоги, text="Блоги")
        self._вкладки.add(self._вкладкаНазначения, text="Назначения")
        self._вкладки.add(self._вкладкаДоступ, text="Доступ к разделам")
        self._построитьБлоги()
        self._построитьНазначения()
        self._построитьДоступ()
        self.обновить()

    # =============== вкладка «Блоги» ===================================
    def _построитьБлоги(self) -> None:
        в = self._вкладкаБлоги
        кнопки = tk.Frame(в)
        кнопки.pack(fill="x")
        ttk.Button(кнопки, text="Создать блог", command=lambda: self._названиеНового.focus_set()).pack(side="left")
        ttk.Button(кнопки, text="Удалить блог", command=self.удалитьБлог).pack(side="left", padx=8)
        ttk.Button(кнопки, text="Настройки блога", command=self._настройки).pack(side="left")

        self._таблицаБлогов = ttk.Treeview(в, columns=("название", "описание", "авторы", "редакторы"),
                                           show="headings", height=6, selectmode="browse")
        for колонка, подпись, ширина in (("название", "Название", 200), ("описание", "Описание", 340),
                                         ("авторы", "Авторы", 80), ("редакторы", "Редакторы", 90)):
            self._таблицаБлогов.heading(колонка, text=подпись)
            self._таблицаБлогов.column(колонка, width=ширина, anchor="w")
        self._таблицаБлогов.pack(fill="x", pady=10)

        self._формаНазначения(в, "Назначение сотрудника на блог", "блоги")

        tk.Label(в, text="Параметры нового блога", font=ШРИФТ_ЖИРНЫЙ, anchor="w").pack(fill="x", pady=(14, 4))
        строка = tk.Frame(в)
        строка.pack(fill="x")
        tk.Label(строка, text="Название", fg=СЕРЫЙ, font=ШРИФТ).grid(row=0, column=0, sticky="w")
        tk.Label(строка, text="Описание", fg=СЕРЫЙ, font=ШРИФТ).grid(row=0, column=1, sticky="w", padx=8)
        self._названиеНового = ttk.Entry(строка, width=28)
        self._названиеНового.grid(row=1, column=0)
        self._описаниеНового = ttk.Entry(строка, width=60)
        self._описаниеНового.grid(row=1, column=1, padx=8)
        ttk.Button(строка, text="Создать", command=self.создатьБлог).grid(row=1, column=2)

    def создатьБлог(self) -> None:
        if self._окно.управлятьБлогом("создать", {"название": self._названиеНового.get(),
                                                  "описание": self._описаниеНового.get()}):
            self._названиеНового.delete(0, "end")
            self._описаниеНового.delete(0, "end")
            self.обновить()

    def удалитьБлог(self) -> None:
        блог = self._выбранныйБлог()
        if блог is None:
            self._окно.показатьОшибку("Выберите блог в таблице")
            return
        if messagebox.askyesno("Удаление блога", f"Удалить блог «{блог.название}» и его назначения?"):
            if self._окно.управлятьБлогом("удалить", {"блог": блог}):
                self.обновить()

    def _настройки(self) -> None:
        блог = self._выбранныйБлог()
        if блог is None:
            self._окно.показатьОшибку("Выберите блог в таблице")
            return
        значение = simpledialog.askstring("Настройки блога", f"Настройки блога «{блог.название}»:",
                                          initialvalue=блог.настройки, parent=self)
        if значение is not None and self._окно.управлятьБлогом("настройки", {"блог": блог, "настройки": значение}):
            self.обновить()

    def _выбранныйБлог(self):
        выбор = self._таблицаБлогов.selection()
        return self._блогиПоСтроке.get(выбор[0]) if выбор else None

    # =============== общая форма «Сотрудник — Блог — Роль» ================
    def _формаНазначения(self, родитель, заголовок: str, ключ: str) -> None:
        tk.Label(родитель, text=заголовок, font=ШРИФТ_ЖИРНЫЙ, anchor="w").pack(fill="x", pady=(14, 4))
        строка = tk.Frame(родитель)
        строка.pack(fill="x")
        for колонка, подпись in enumerate(("Сотрудник", "Блог", "Роль")):
            tk.Label(строка, text=подпись, fg=СЕРЫЙ, font=ШРИФТ).grid(row=0, column=колонка, sticky="w", padx=4)
        сотрудник = ttk.Combobox(строка, state="readonly", width=26)
        блог = ttk.Combobox(строка, state="readonly", width=26)
        роль = ttk.Combobox(строка, state="readonly", width=12, values=list(Назначение.РОЛИ))
        роль.set(Назначение.РОЛИ[0])
        сотрудник.grid(row=1, column=0, padx=4)
        блог.grid(row=1, column=1, padx=4)
        роль.grid(row=1, column=2, padx=4)
        ttk.Button(строка, text="Назначить",
                   command=lambda: self.назначитьСотрудников(сотрудник.get(), блог.get(), роль.get())
                   ).grid(row=1, column=3, padx=8)
        if not hasattr(self, "_формы"):
            self._формы = []
        self._формы.append((сотрудник, блог))

    def назначитьСотрудников(self, имяСотрудника: str, названиеБлога: str, роль: str) -> None:
        сотрудник = self._сотрудники.get(имяСотрудника)
        блог = self._блоги.get(названиеБлога)
        if сотрудник is None or блог is None:
            self._окно.показатьОшибку("Выберите сотрудника и блог")
            return
        if self._окно.управлятьБлогом("назначить", {"пользователь": сотрудник, "блог": блог, "роль": роль}):
            self.обновить()

    # =============== вкладка «Назначения» ================================
    def _построитьНазначения(self) -> None:
        в = self._вкладкаНазначения
        фильтры = tk.Frame(в)
        фильтры.pack(fill="x")
        tk.Label(фильтры, text="Блог", fg=СЕРЫЙ, font=ШРИФТ).grid(row=0, column=0, sticky="w")
        tk.Label(фильтры, text="Роль", fg=СЕРЫЙ, font=ШРИФТ).grid(row=0, column=1, sticky="w", padx=8)
        self._фильтрБлога = ttk.Combobox(фильтры, state="readonly", width=28)
        self._фильтрРоли = ttk.Combobox(фильтры, state="readonly", width=16, values=["Все роли", *Назначение.РОЛИ])
        self._фильтрРоли.set("Все роли")
        self._фильтрБлога.grid(row=1, column=0)
        self._фильтрРоли.grid(row=1, column=1, padx=8)
        for поле in (self._фильтрБлога, self._фильтрРоли):
            поле.bind("<<ComboboxSelected>>", lambda _e: self._обновитьНазначения())

        self._таблицаНазначений = ttk.Treeview(в, columns=("сотрудник", "блог", "роль"), show="headings",
                                               height=8, selectmode="browse")
        for колонка, подпись in (("сотрудник", "Сотрудник"), ("блог", "Блог"), ("роль", "Роль")):
            self._таблицаНазначений.heading(колонка, text=подпись)
            self._таблицаНазначений.column(колонка, width=260, anchor="w")
        self._таблицаНазначений.pack(fill="x", pady=10)
        self._формаНазначения(в, "Новое назначение", "назначения")

    def _обновитьНазначения(self) -> None:
        блог = self._блоги.get(self._фильтрБлога.get())
        роль = self._фильтрРоли.get()
        for строка in self._таблицаНазначений.get_children():
            self._таблицаНазначений.delete(строка)
        for н in self._окно.блоги.назначения(блог, None if роль == "Все роли" else роль):
            self._таблицаНазначений.insert("", "end", values=(н.пользователь.имя, н.блог.название, н.роль))

    # =============== вкладка «Доступ к разделам» =========================
    def _построитьДоступ(self) -> None:
        в = self._вкладкаДоступ
        левая = tk.Frame(в)
        левая.pack(side="left", fill="y", padx=(0, 20))
        tk.Label(левая, text="Поиск сотрудника", fg=СЕРЫЙ, font=ШРИФТ, anchor="w").pack(fill="x")
        self._поискСотрудника = ttk.Entry(левая, width=34)
        self._поискСотрудника.pack(fill="x", pady=(2, 8))
        self._поискСотрудника.bind("<KeyRelease>", lambda _e: self._заполнитьСписокСотрудников())
        tk.Label(левая, text="Сотрудники", font=ШРИФТ_ЖИРНЫЙ, anchor="w").pack(fill="x")
        self._списокСотрудников = tk.Listbox(левая, height=12, exportselection=False, font=ШРИФТ)
        self._списокСотрудников.pack(fill="y", expand=True)
        self._списокСотрудников.bind("<<ListboxSelect>>", lambda _e: self._показатьДоступ())

        правая = tk.Frame(в, bd=1, relief="solid", padx=14, pady=12)
        правая.pack(side="left", fill="both", expand=True)
        self._заголовокДоступа = tk.Label(правая, text="Выберите сотрудника слева", font=ШРИФТ_ЖИРНЫЙ, anchor="w")
        self._заголовокДоступа.pack(fill="x")
        tk.Label(правая, text="Отметьте разделы системы, доступные сотруднику", fg=СЕРЫЙ, anchor="w",
                 font=ШРИФТ).pack(fill="x", pady=(0, 8))
        self._флажки: Dict[str, tk.BooleanVar] = {}
        for ключ, название in РАЗДЕЛЫ:
            переменная = tk.BooleanVar(value=True)
            self._флажки[ключ] = переменная
            флажок = ttk.Checkbutton(правая, text=название, variable=переменная)
            флажок.pack(anchor="w", pady=3)
            if ключ == "лента":
                флажок.configure(state="disabled")
                tk.Label(правая, text="доступен всем", fg=СЕРЫЙ, font=("Segoe UI", 9)).pack(anchor="w", padx=22)
        кнопки = tk.Frame(правая, pady=12)
        кнопки.pack(fill="x")
        ttk.Button(кнопки, text="Сохранить доступ", command=self._сохранитьДоступ).pack(side="left")
        ttk.Button(кнопки, text="Сбросить", command=self._сбросить).pack(side="left", padx=8)

    def _заполнитьСписокСотрудников(self) -> None:
        образец = self._поискСотрудника.get().strip().casefold()
        self._видимые = [п for п in self._окно.аутентификация.пользователи() if образец in п.имя.casefold()]
        self._списокСотрудников.delete(0, "end")
        for п in self._видимые:
            self._списокСотрудников.insert("end", f"{п.имя}  ({п.роль})")

    def _выбранныйСотрудник(self):
        выбор = self._списокСотрудников.curselection()
        return self._видимые[выбор[0]] if выбор else None

    def _показатьДоступ(self) -> None:
        сотрудник = self._выбранныйСотрудник()
        if сотрудник is None:
            return
        self._заголовокДоступа.configure(text=f"Доступ к разделам: {сотрудник.имя}")
        for ключ, переменная in self._флажки.items():
            переменная.set(self._окно.аутентификация.проверитьПраво(сотрудник, ключ))

    def _сохранитьДоступ(self) -> None:
        сотрудник = self._выбранныйСотрудник()
        if сотрудник is None:
            self._окно.показатьОшибку("Выберите сотрудника")
            return
        self._окно.настроитьДоступ(сотрудник, {к: п.get() for к, п in self._флажки.items() if к != "лента"})

    def _сбросить(self) -> None:
        сотрудник = self._выбранныйСотрудник()
        if сотрудник is not None:
            self._окно.аутентификация.сброситьДоступ(сотрудник)
            self._показатьДоступ()

    # =============== обновление данных ==================================
    def обновить(self) -> None:
        блоги = self._окно.блоги.блоги()
        self._блоги = {б.название: б for б in блоги}
        self._сотрудники = {п.имя: п for п in self._окно.аутентификация.пользователи()}
        self._блогиПоСтроке = {}
        for строка in self._таблицаБлогов.get_children():
            self._таблицаБлогов.delete(строка)
        for б in блоги:
            идентификатор = self._таблицаБлогов.insert("", "end", values=(
                б.название, б.описание,
                len(self._окно.блоги.назначения(б, "Автор")), len(self._окно.блоги.назначения(б, "Редактор"))))
            self._блогиПоСтроке[идентификатор] = б
        for сотрудник, блог in getattr(self, "_формы", []):
            сотрудник.configure(values=list(self._сотрудники))
            блог.configure(values=list(self._блоги))
        self._фильтрБлога.configure(values=["Все блоги", *self._блоги])
        if not self._фильтрБлога.get():
            self._фильтрБлога.set("Все блоги")
        self._обновитьНазначения()
        self._заполнитьСписокСотрудников()

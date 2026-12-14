"""Заглушка tkinter: позволяет выполнить код окон там, где Tcl/Tk не установлен.

Проверяет логику форм и вызовы контроллеров, но не внешний вид — окна нужно один раз
запустить вручную (python main.py).
"""
from __future__ import annotations

import sys
import types


class Виджет:
    def __init__(self, *args, **параметры):
        self._родитель = args[0] if args and isinstance(args[0], Виджет) else None
        self._опции = dict(параметры)
        self._дети = []
        self._значение = ""
        self._элементы = []
        self._выбор = ()
        self._уничтожен = False
        if self._родитель is not None:
            self._родитель._дети.append(self)

    # --- общее
    def winfo_children(self):
        return [д for д in self._дети if not д._уничтожен]

    def destroy(self):
        self._уничтожен = True
        for д in self._дети:
            д.destroy()

    def configure(self, **параметры):
        self._опции.update(параметры)
        if "text" in параметры and not isinstance(self, (Entry, Text)):
            self._значение = параметры["text"]

    config = configure

    def cget(self, ключ):
        return self._опции.get(ключ)

    def __setitem__(self, ключ, значение):
        self._опции[ключ] = значение

    def __getitem__(self, ключ):
        return self._опции.get(ключ)

    _ПУСТЫЕ_МЕТОДЫ = {
        "pack", "pack_forget", "grid", "place", "bind", "focus_set", "columnconfigure", "rowconfigure",
        "heading", "column", "yview", "yview_moveto", "create_window", "itemconfigure", "bbox",
        "protocol", "geometry", "minsize", "see", "state", "tag_configure", "config_state",
    }

    def __getattr__(self, имя):
        # только настоящие методы tkinter; прочее — AttributeError, как и в реальной библиотеке,
        # иначе hasattr(виджет, "показатьОшибку") всегда был бы истинным
        if имя in self._ПУСТЫЕ_МЕТОДЫ:
            return lambda *a, **k: None
        raise AttributeError(имя)

    # --- поля ввода
    def get(self, *args):
        return self._значение

    def set(self, значение):
        self._значение = значение

    def insert(self, индекс, текст, *остальное):
        if isinstance(self, Listbox):
            self._элементы.append(текст)
        elif индекс in ("end", "END") or индекс == "1.0" and not self._значение:
            self._значение += текст
        else:
            self._значение = текст + self._значение

    def delete(self, *args):
        if isinstance(self, Listbox):
            if len(args) == 2:
                self._элементы.clear()
            else:
                del self._элементы[args[0]]
        else:
            self._значение = ""

    def current(self, индекс):
        значения = self._опции.get("values") or []
        self._значение = значения[индекс]

    def curselection(self):
        return self._выбор

    def selection_set(self, индекс):
        self._выбор = (индекс,)

    def selection(self):
        return self._выбор

    def get_children(self):
        return [д for д in self._дети if not д._уничтожен]

    def invoke(self):
        команда = self._опции.get("command")
        if команда:
            команда()


class Tk(Виджет):
    def __init__(self):
        super().__init__()
        self.заголовок = ""

    def title(self, текст=None):
        if текст is not None:
            self.заголовок = текст
        return self.заголовок

    def mainloop(self):
        pass


class Frame(Виджет): ...
class Label(Виджет): ...
class Button(Виджет): ...
class Canvas(Виджет): ...
class Listbox(Виджет): ...
class Text(Виджет): ...
class Entry(Виджет): ...
class Scrollbar(Виджет): ...
class Combobox(Виджет): ...
class Radiobutton(Виджет): ...
class Checkbutton(Виджет): ...
class Notebook(Виджет):
    def add(self, *a, **k): ...


class Treeview(Виджет):
    def insert(self, родитель, индекс, **параметры):
        строка = Виджет(self)
        строка._значения = параметры.get("values")
        return строка

    def delete(self, строка):
        строка._уничтожен = True


class _Переменная:
    def __init__(self, *a, value=None, **k):
        self._v = value

    def get(self):
        return self._v

    def set(self, значение):
        self._v = значение


class StringVar(_Переменная): ...
class BooleanVar(_Переменная): ...
class IntVar(_Переменная): ...


class _Диалоги:
    сообщения: list = []
    ответ_askyesno = True
    путь_файла = ""
    строка_askstring = ""


def установить() -> types.ModuleType:
    """Подменяет tkinter в sys.modules и возвращает словарь журнала диалогов."""
    tk = types.ModuleType("tkinter")
    for класс in (Tk, Frame, Label, Button, Canvas, Listbox, Text, Entry, StringVar, BooleanVar, IntVar):
        setattr(tk, класс.__name__, класс)
    ttk = types.ModuleType("tkinter.ttk")
    for класс in (Frame, Label, Button, Entry, Combobox, Radiobutton, Checkbutton, Notebook, Treeview, Scrollbar):
        setattr(ttk, класс.__name__, класс)
    messagebox = types.ModuleType("tkinter.messagebox")
    messagebox.showerror = lambda з, с, **k: _Диалоги.сообщения.append(("ошибка", с))
    messagebox.showinfo = lambda з, с, **k: _Диалоги.сообщения.append(("инфо", с))
    messagebox.askyesno = lambda з, с, **k: _Диалоги.ответ_askyesno
    filedialog = types.ModuleType("tkinter.filedialog")
    filedialog.askopenfilename = lambda **k: _Диалоги.путь_файла
    simpledialog = types.ModuleType("tkinter.simpledialog")
    simpledialog.askstring = lambda *a, **k: _Диалоги.строка_askstring
    tk.ttk, tk.messagebox, tk.filedialog, tk.simpledialog = ttk, messagebox, filedialog, simpledialog
    sys.modules.update({"tkinter": tk, "tkinter.ttk": ttk, "tkinter.messagebox": messagebox,
                        "tkinter.filedialog": filedialog, "tkinter.simpledialog": simpledialog})
    return _Диалоги

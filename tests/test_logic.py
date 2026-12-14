"""Тесты сущностей, контроллеров, хранилища и навигатора (без tkinter)."""
import os
import sys
import unittest
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from entities import (Автор, Администратор, Редактор, Читатель, Пользователь, Пост, СтатусПоста,
                      НедопустимыйПереход)
from main import Приложение
from services import ОшибкаВхода
from ui.navigator import Навигатор, НедопустимыйПереходОкон, Окно


class ТестСущностей(unittest.TestCase):
    def setUp(self):
        self.автор = Автор.создать(1, "a", "pw", "А")
        self.пост = Пост(None, None, self.автор, "З", "Т")

    def test_пароль_хранится_хэшем(self):
        self.assertNotIn("pw", self.автор.хэшПароля)
        self.assertTrue(self.автор.проверитьПароль("pw"))
        self.assertFalse(self.автор.проверитьПароль("не pw"))

    def test_пользователь_абстрактный(self):
        with self.assertRaises(TypeError):
            Пользователь(1, "x", "y", "z")

    def test_жизненный_цикл_поста(self):
        self.assertIs(self.пост.статус, СтатусПоста.ЧЕРНОВИК)
        self.пост.изменитьСтатус(СтатусПоста.НА_МОДЕРАЦИИ)
        self.пост.опубликовать()
        self.assertIs(self.пост.статус, СтатусПоста.ОПУБЛИКОВАН)
        self.assertIsNotNone(self.пост.датаПубликации)

    def test_недопустимый_переход(self):
        with self.assertRaises(НедопустимыйПереход):
            self.пост.опубликовать()  # из черновика сразу нельзя
        self.пост.изменитьСтатус(СтатусПоста.НА_МОДЕРАЦИИ)
        self.пост.опубликовать()
        with self.assertRaises(НедопустимыйПереход):
            self.пост.изменитьСтатус(СтатусПоста.ЧЕРНОВИК)

    def test_причина_отклонения_обязательна(self):
        self.пост.изменитьСтатус(СтатусПоста.НА_МОДЕРАЦИИ)
        for пустая in ("", "   ", None):
            with self.assertRaises(ValueError):
                self.пост.отклонить(пустая)
        self.assertIs(self.пост.статус, СтатусПоста.НА_МОДЕРАЦИИ)  # статус не изменился
        self.пост.отклонить("Нужны даты")
        self.assertEqual(self.пост.причинаОтклонения, "Нужны даты")


class ТестСервисов(unittest.TestCase):
    def setUp(self):
        self.п = Приложение()
        self.люди = {у.логин: у for у in self.п.аутентификация.пользователи()}
        self.новости = self.п.блоги.блоги()[0]
        self.addCleanup(self.п.хранилище.закрыть)

    def test_вход(self):
        self.assertIsInstance(self.п.аутентификация.войти("petrov", "1234").пользователь, Автор)
        for логин, пароль in (("petrov", "неверный"), ("нет такого", "1234"), ("", "")):
            with self.assertRaises(ОшибкаВхода):
                self.п.аутентификация.войти(логин, пароль)

    def test_права_по_ролям(self):
        права = self.п.аутентификация.проверитьПраво
        self.assertTrue(права(self.люди["petrov"], "создание поста"))
        self.assertFalse(права(self.люди["reader"], "создание поста"))
        self.assertTrue(права(self.люди["ivanova"], "модерация"))
        self.assertFalse(права(self.люди["petrov"], "модерация"))
        self.assertTrue(права(self.люди["admin"], "администрирование"))
        self.assertFalse(права(self.люди["ivanova"], "администрирование"))
        self.assertTrue(права(self.люди["reader"], "лента"))

    def test_настройка_доступа_и_сброс(self):
        ау = self.п.аутентификация
        ау.настроитьДоступ(self.люди["petrov"], "модерация", True)
        self.assertTrue(ау.проверитьПраво(self.люди["petrov"], "модерация"))
        ау.настроитьДоступ(self.люди["petrov"], "создание поста", False)
        self.assertFalse(ау.проверитьПраво(self.люди["petrov"], "создание поста"))
        ау.настроитьДоступ(self.люди["petrov"], "лента", False)
        self.assertTrue(ау.проверитьПраво(self.люди["petrov"], "лента"))  # «Лента» не отключается
        ау.сброситьДоступ(self.люди["petrov"])
        self.assertTrue(ау.проверитьПраво(self.люди["petrov"], "создание поста"))
        with self.assertRaises(ValueError):
            ау.настроитьДоступ(self.люди["petrov"], "несуществующий", True)

    def _черновик(self, **изменения):
        данные = {"блог": self.новости, "автор": self.люди["petrov"], "заголовок": "Тест", "текст": "Текст"}
        данные.update(изменения)
        return self.п.посты.сохранитьЧерновик(данные)

    def test_сценарий_создания_и_модерации(self):
        пост = self._черновик(изображения=["a.png"])
        self.assertIs(пост.статус, СтатусПоста.ЧЕРНОВИК)
        self.assertNotIn(пост.id, [p.id for p in self.п.поиск.найти()])  # черновик не виден читателям
        self.п.посты.отправитьНаМодерацию(пост)
        self.assertIn(пост.id, [p.id for p in self.п.модерация.очередь()])
        self.п.модерация.принятьРешение(пост, "одобрить")
        self.assertIn(пост.id, [p.id for p in self.п.поиск.найти()])
        self.assertIs(self.п.хранилище.загрузить(пост.id).статус, СтатусПоста.ОПУБЛИКОВАН)

    def test_отклонение_и_доработка(self):
        пост = self._черновик()
        self.п.посты.отправитьНаМодерацию(пост)
        with self.assertRaises(ValueError):
            self.п.модерация.принятьРешение(пост, "отклонить", " ")
        self.п.модерация.принятьРешение(пост, "отклонить", "Мало деталей")
        self.assertIs(self.п.хранилище.загрузить(пост.id).статус, СтатусПоста.ОТКЛОНЁН)
        исправленный = self._черновик(id=пост.id, текст="Больше деталей")
        self.assertIs(исправленный.статус, СтатусПоста.ЧЕРНОВИК)
        self.п.посты.отправитьНаМодерацию(исправленный)  # повторная отправка
        self.assertIs(self.п.хранилище.загрузить(пост.id).статус, СтатусПоста.НА_МОДЕРАЦИИ)

    def test_решение_только_по_посту_на_модерации(self):
        пост = self._черновик()
        with self.assertRaises(НедопустимыйПереход):
            self.п.модерация.принятьРешение(пост, "одобрить")

    def test_валидация_черновика(self):
        for плохое in ({"заголовок": " "}, {"текст": ""}, {"блог": None}, {"изображения": ["doc.pdf"]}):
            with self.assertRaises(ValueError):
                self._черновик(**плохое)

    def test_правка_и_удаление_только_опубликованных(self):
        черновик = self._черновик()
        with self.assertRaises(НедопустимыйПереход):
            self.п.посты.удалитьПост(черновик)
        опубликованный = self.п.поиск.найти()[0]
        self.п.посты.изменитьПост(опубликованный, "Новый заголовок", "Новый текст")
        self.assertEqual(self.п.хранилище.загрузить(опубликованный.id).заголовок, "Новый заголовок")
        self.п.посты.удалитьПост(опубликованный)
        self.assertIsNone(self.п.хранилище.загрузить(опубликованный.id))

    def test_поиск(self):
        self.assertEqual(len(self.п.поиск.найти()), 3)
        self.assertEqual(len(self.п.поиск.найти("ТРЕКЕР")), 1)  # без учёта регистра
        self.assertEqual(len(self.п.поиск.найти("трекер задач")), 1)
        self.assertEqual(len(self.п.поиск.найти("такого нет нигде")), 0)
        self.assertEqual(len(self.п.поиск.найти(блог=self.новости)), 1)
        сегодня = date.today()
        self.assertEqual(len(self.п.поиск.найти(дата=(сегодня - timedelta(days=16), None))), 1)
        self.assertEqual(len(self.п.поиск.найти(дата=(None, сегодня - timedelta(days=16)))), 2)

    def test_комментарии_и_оценки(self):
        пост = self.п.поиск.найти()[0]
        вз = self.п.взаимодействие
        было = len(вз.комментарииПоста(пост))
        вз.добавитьКомментарий(пост, "Привет", self.люди["reader"])
        self.assertEqual(len(вз.комментарииПоста(пост)), было + 1)
        with self.assertRaises(ValueError):
            вз.добавитьКомментарий(пост, "  ", self.люди["reader"])
        вз.добавитьОценку(пост, 1, self.люди["ivanova"])
        среднее = вз.средняяОценка(пост)
        вз.добавитьОценку(пост, 1, self.люди["ivanova"])  # повторная оценка заменяет, а не добавляет
        self.assertEqual(вз.средняяОценка(пост), среднее)
        for плохая in (0, 6, "5", None):
            with self.assertRaises(ValueError):
                вз.добавитьОценку(пост, плохая, self.люди["reader"])

    def test_блоги_и_назначения(self):
        бк = self.п.блоги
        нов = бк.создать("Спорт", "Секции")
        with self.assertRaises(ValueError):
            бк.создать("спорт")  # дубль названия
        with self.assertRaises(ValueError):
            бк.создать("  ")
        бк.назначить(self.люди["reader"], нов, "Автор")
        self.assertEqual(бк.блогиПользователя(self.люди["reader"], "Автор"), [нов])
        self.assertEqual(len(бк.назначить(self.люди["reader"], нов, "Автор").блог.название), 5)
        self.assertEqual(len(бк.назначения(нов)), 1)  # дубль не создан
        with self.assertRaises(ValueError):
            бк.назначить(self.люди["reader"], нов, "Администратор")
        бк.удалить(нов)
        self.assertEqual(бк.назначения(нов), [])


class ТестНавигатора(unittest.TestCase):
    def setUp(self):
        self.п = Приложение(тестовыеДанные=True)
        self.люди = {у.логин: у for у in self.п.аутентификация.пользователи()}
        self.нав = Навигатор(self.п.аутентификация.проверитьПраво)
        self.addCleanup(self.п.хранилище.закрыть)

    def test_начало_и_вход(self):
        self.assertIs(self.нав.состояние, Окно.ФОРМА_ВХОДА)
        with self.assertRaises(НедопустимыйПереходОкон):
            self.нав.перейти("модерация", self.люди["ivanova"])  # без входа меню недоступно
        self.нав.перейти("вход_успешен", self.люди["ivanova"])
        self.assertIs(self.нав.состояние, Окно.ЛЕНТА)

    def test_переходы_по_ролям(self):
        сценарии = {
            "petrov": ("написать_пост", Окно.ФОРМА_ПОСТА, ("модерация", "администрирование")),
            "ivanova": ("модерация", Окно.ФОРМА_МОДЕРАЦИИ, ("написать_пост", "администрирование")),
            "admin": ("администрирование", Окно.ПАНЕЛЬ_АДМИНИСТРАТОРА, ("написать_пост", "модерация")),
            "reader": (None, None, ("написать_пост", "модерация", "администрирование")),
        }
        for логин, (разрешённое, окно, запрещённые) in сценарии.items():
            with self.subTest(логин):
                нав = Навигатор(self.п.аутентификация.проверитьПраво)
                нав.перейти("вход_успешен", self.люди[логин])
                for событие in запрещённые:
                    self.assertFalse(нав.возможен(событие, self.люди[логин]))
                if разрешённое:
                    self.assertIs(нав.перейти(разрешённое, self.люди[логин]), окно)
                    self.assertIs(нав.перейти("лента", self.люди[логин]), Окно.ЛЕНТА)

    def test_просмотр_поста_и_кнопки_редактора(self):
        автор, редактор = self.люди["petrov"], self.люди["ivanova"]
        self.нав.перейти("вход_успешен", автор)
        self.нав.перейти("открыть", автор)
        self.assertIs(self.нав.состояние, Окно.ПРОСМОТР_ПОСТА)
        self.assertFalse(self.нав.возможен("редактировать", автор))
        self.assertFalse(self.нав.возможен("удалить", автор))
        self.assertTrue(self.нав.возможен("редактировать", редактор))
        self.нав.перейти("удалить", редактор)
        self.assertIs(self.нав.состояние, Окно.ЛЕНТА)

    def test_выход_и_завершение(self):
        self.нав.перейти("вход_успешен", self.люди["admin"])
        self.нав.перейти("администрирование", self.люди["admin"])
        self.нав.перейти("выйти")
        self.assertIs(self.нав.состояние, Окно.ФОРМА_ВХОДА)
        self.нав.перейти("закрыть_приложение")
        self.assertIsNone(self.нав.состояние)
        with self.assertRaises(НедопустимыйПереходОкон):
            self.нав.перейти("вход_успешен", self.люди["admin"])

    def test_неизвестное_событие(self):
        self.нав.перейти("вход_успешен", self.люди["reader"])
        with self.assertRaises(НедопустимыйПереходОкон):
            self.нав.перейти("вынести_решение_очередь_пуста", self.люди["reader"])


if __name__ == "__main__":
    unittest.main()

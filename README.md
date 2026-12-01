# 🧪 Django testing — тесты двух Django-проектов

Покрытие тестами двух проектов: **YaNews** на pytest и **YaNote** на unittest. Всего 29 тестов: маршруты, содержимое страниц, бизнес-логика и права доступа.

| Проект | Инструменты | Тестов | Что проверяется |
|---|---|---|---|
| YaNews — новости и комментарии | pytest, pytest-django | 15 | доступность страниц и редиректы; лимит и сортировка новостей и комментариев; форма комментария для анонима и пользователя; редактирование и удаление комментария только автором; фильтр запрещённых слов |
| YaNote — заметки | unittest (Django `TestCase`) | 14 | доступ к заметке только автору; редиректы анонима; создание, редактирование и удаление; уникальность slug и его автогенерация |

## Стек

Python · Django 3.2 · pytest · pytest-django · unittest · flake8

## Запуск

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
bash run_tests.sh   # flake8 и тесты обоих проектов
```

Отдельно по проектам:

```bash
cd ya_news && pytest
cd ya_note && pytest
```

## Структура

```
ya_news/news/pytest_tests/   # test_routes.py, test_content.py, test_logic.py
ya_note/notes/tests/         # test_routes.py, test_content.py, test_logic.py
```

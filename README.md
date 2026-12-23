# РГЗ «Рецепты»

Расчётно-графическое задание по дисциплине «WEB-программирование, 2 часть».

**Вариант 3 «Рецепты». Выполнила: Ерина Милана Вячеславна, ФБИ-43.**

В репозитории только РГЗ (лабораторные работы — в отдельном репозитории GitLab).

## Технологии

Python, Flask, Flask-SQLAlchemy (SQLAlchemy ORM), PostgreSQL, HTML, CSS, JavaScript, REST API (fetch, JSON).

## Запуск

1. Создать базу данных PostgreSQL и пользователя `erina_milana_orm` (пароль `12345`),
   параметры подключения задаются в `app.py`:

```sql
CREATE USER erina_milana_orm WITH PASSWORD '12345';
CREATE DATABASE erina_milana_orm OWNER erina_milana_orm;
```

2. Установить зависимости и заполнить базу:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python rgz_seed.py          # таблицы RGZ, администратор и 105 рецептов
flask --app app run --debug
```

3. Открыть <http://127.0.0.1:5000/rgz/>.

**Администратор:** логин `admin`, пароль `Admin_2026`.

## Структура

- `app.py` — приложение Flask, подключение блупринта РГЗ;
- `rgz.py` — маршруты страниц и REST API;
- `rgz_data.py` — данные 105 рецептов (названия, категории, ингредиенты, шаги);
- `rgz_seed.py` — заполнение базы данных;
- `db/models.py` — модели SQLAlchemy (`rgz_users`, `rgz_recipes`, `rgz_ingredients`, `rgz_recipe_ingredients`);
- `templates/rgz/*.html` — страницы: главная, вход, регистрация, форма рецепта;
- `static/rgz/rgz.css`, `rgz.js`, `recipe_form.js` — стили и скрипты;
- `static/rgz/recipes/*.jpg` — фотографии блюд.

## REST API

- `GET /rgz/api/recipes?q=&ingredients=&mode=all|any` — список и поиск: по названию и/или ингредиентам
  (`mode=all` — должны быть все ингредиенты, `mode=any` — хотя бы один);
- `GET /rgz/api/recipes/<id>` — один рецепт;
- `POST /rgz/api/recipes` — добавить рецепт (только администратор);
- `PUT /rgz/api/recipes/<id>` — изменить рецепт (только администратор);
- `DELETE /rgz/api/recipes/<id>` — удалить рецепт (только администратор).

Страницы РГЗ: `/rgz/`, `/rgz/login`, `/rgz/register`, `/rgz/admin/recipe/new`,
`/rgz/admin/recipe/<id>/edit`. Администратору доступны кнопки добавления, редактирования и удаления рецептов;
неавторизованный пользователь может только смотреть и искать рецепты. Зарегистрированный пользователь может
выйти и удалить свой аккаунт.

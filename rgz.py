# -*- coding: utf-8 -*-
from flask import Blueprint, render_template, request, redirect, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

from db import db
from db.models import rgz_users, rgz_recipes, rgz_ingredients

rgz = Blueprint('rgz', __name__)

ADMIN_LOGIN = 'admin'
ADMIN_PASSWORD = 'Admin_2026'

CATEGORIES = ['Супы', 'Салаты', 'Основные блюда', 'Выпечка и десерты',
              'Завтраки', 'Закуски', 'Напитки']

PUNCTUATION = set('!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~')


def valid_login(s):
    return (3 <= len(s) <= 30 and
            all(c.isascii() and (c.isalnum() or c in '_.-') for c in s))


def valid_password(s):
    return (6 <= len(s) <= 100 and
            all(c.isascii() and (c.isalnum() or c in PUNCTUATION) for c in s))


def get_user():
    login = session.get('rgz_login')
    if not login:
        return None
    return rgz_users.query.filter_by(login=login).first()


def recipe_to_dict(recipe):
    return {
        'id': recipe.id,
        'title': recipe.title,
        'category': recipe.category,
        'steps': recipe.steps,
        'image': recipe.image,
        'ingredients': [i.name for i in recipe.ingredients]
    }


def error(msg, status=400):
    return jsonify({'error': msg}), status


@rgz.route('/rgz/')
def index():
    return render_template('rgz/index.html', user=get_user())


@rgz.route('/rgz/register', methods=['GET', 'POST'])
def register():
    error_text = ''
    if request.method == 'POST':
        login_form = (request.form.get('login') or '').strip()
        password_form = request.form.get('password') or ''
        password_repeat = request.form.get('password_repeat') or ''

        if not login_form or not password_form:
            error_text = 'Заполните логин и пароль'
        elif not valid_login(login_form):
            error_text = 'Логин: от 3 до 30 символов, только латинские буквы, цифры и знаки _ . -'
        elif not valid_password(password_form):
            error_text = 'Пароль: не менее 6 символов, только латинские буквы, цифры и знаки препинания'
        elif password_form != password_repeat:
            error_text = 'Пароли не совпадают'
        elif rgz_users.query.filter_by(login=login_form).first():
            error_text = 'Такой пользователь уже существует'
        else:
            new_user = rgz_users(login=login_form,
                                 password=generate_password_hash(password_form),
                                 is_admin=False)
            db.session.add(new_user)
            db.session.commit()
            session['rgz_login'] = new_user.login
            return redirect('/rgz/')

    return render_template('rgz/register.html', user=get_user(), error=error_text)


@rgz.route('/rgz/login', methods=['GET', 'POST'])
def login():
    error_text = ''
    if request.method == 'POST':
        login_form = (request.form.get('login') or '').strip()
        password_form = request.form.get('password') or ''
        user = rgz_users.query.filter_by(login=login_form).first()
        if user and check_password_hash(user.password, password_form):
            session['rgz_login'] = user.login
            return redirect('/rgz/')
        error_text = 'Неверный логин или пароль'

    return render_template('rgz/login.html', user=get_user(), error=error_text)


@rgz.route('/rgz/logout')
def logout():
    session.pop('rgz_login', None)
    return redirect('/rgz/')


@rgz.route('/rgz/delete-account', methods=['POST'])
def delete_account():
    user = get_user()
    if user:
        db.session.delete(user)
        db.session.commit()
        session.pop('rgz_login', None)
    return redirect('/rgz/')


@rgz.route('/rgz/admin/recipe/new')
def new_recipe():
    user = get_user()
    if not user or not user.is_admin:
        return redirect('/rgz/')
    return render_template('rgz/recipe_form.html', user=user, recipe=None,
                           categories=CATEGORIES)


@rgz.route('/rgz/admin/recipe/<int:recipe_id>/edit')
def edit_recipe(recipe_id):
    user = get_user()
    if not user or not user.is_admin:
        return redirect('/rgz/')
    recipe = rgz_recipes.query.get_or_404(recipe_id)
    return render_template('rgz/recipe_form.html', user=user, recipe=recipe,
                           categories=CATEGORIES)


@rgz.route('/rgz/api/recipes', methods=['GET'])
def api_recipes():
    q = request.args.get('q', '').strip().lower()
    ingredients_str = request.args.get('ingredients', '').strip().lower()
    mode = request.args.get('mode', 'all')

    query = rgz_recipes.query
    if q:
        query = query.filter(rgz_recipes.title.ilike(f'%{q}%'))

    recipes = query.order_by(rgz_recipes.id).all()

    wanted = [x.strip() for x in ingredients_str.replace(';', ',').split(',') if x.strip()]

    if wanted:
        def names(recipe):
            return [i.name.lower() for i in recipe.ingredients]

        def has(recipe, w):
            return any(w in name or name in w for name in names(recipe))

        if mode == 'any':
            recipes = [r for r in recipes if any(has(r, w) for w in wanted)]
        else:
            recipes = [r for r in recipes if all(has(r, w) for w in wanted)]

    return jsonify([recipe_to_dict(r) for r in recipes])


@rgz.route('/rgz/api/recipes/<int:recipe_id>', methods=['GET'])
def api_recipe(recipe_id):
    recipe = rgz_recipes.query.get(recipe_id)
    if recipe is None:
        return error('Рецепт не найден', 404)
    return jsonify(recipe_to_dict(recipe))


def parse_recipe(data):
    if not isinstance(data, dict):
        return None, 'Некорректные данные'

    title = (data.get('title') or '').strip()
    category = (data.get('category') or '').strip()
    steps = (data.get('steps') or '').strip()
    image = (data.get('image') or '').strip()
    raw_ing = data.get('ingredients')

    if isinstance(raw_ing, list):
        names = [str(x).strip().lower() for x in raw_ing]
    else:
        names = [x.strip().lower() for x in str(raw_ing or '').split(',')]
    names = [x for x in names if x]

    if not title:
        return None, 'Введите название рецепта'
    if len(title) > 100:
        return None, 'Название не должно быть длиннее 100 символов'
    if category not in CATEGORIES:
        return None, 'Выберите категорию'
    if not steps:
        return None, 'Введите шаги приготовления'
    if not names:
        return None, 'Укажите хотя бы один ингредиент'
    if len(names) > 30:
        return None, 'Слишком много ингредиентов'
    if not image:
        return None, 'Укажите путь к фотографии'

    return {
        'title': title,
        'category': category,
        'steps': steps,
        'image': image,
        'ingredients': names
    }, None


def set_ingredients(recipe, names):
    recipe.ingredients = []
    for name in names:
        ing = rgz_ingredients.query.filter_by(name=name).first()
        if ing is None:
            ing = rgz_ingredients(name=name)
            db.session.add(ing)
        recipe.ingredients.append(ing)


@rgz.route('/rgz/api/recipes', methods=['POST'])
def api_create_recipe():
    user = get_user()
    if not user or not user.is_admin:
        return error('Только администратор может добавлять рецепты', 403)

    data = request.get_json(silent=True) or {}
    parsed, msg = parse_recipe(data)
    if parsed is None:
        return error(msg)

    recipe = rgz_recipes(title=parsed['title'],
                         category=parsed['category'],
                         steps=parsed['steps'],
                         image=parsed['image'])
    set_ingredients(recipe, parsed['ingredients'])
    db.session.add(recipe)
    db.session.commit()
    return jsonify(recipe_to_dict(recipe)), 201


@rgz.route('/rgz/api/recipes/<int:recipe_id>', methods=['PUT'])
def api_update_recipe(recipe_id):
    user = get_user()
    if not user or not user.is_admin:
        return error('Только администратор может редактировать рецепты', 403)

    recipe = rgz_recipes.query.get(recipe_id)
    if recipe is None:
        return error('Рецепт не найден', 404)

    data = request.get_json(silent=True) or {}
    parsed, msg = parse_recipe(data)
    if parsed is None:
        return error(msg)

    recipe.title = parsed['title']
    recipe.category = parsed['category']
    recipe.steps = parsed['steps']
    recipe.image = parsed['image']
    set_ingredients(recipe, parsed['ingredients'])
    db.session.commit()
    return jsonify(recipe_to_dict(recipe))


@rgz.route('/rgz/api/recipes/<int:recipe_id>', methods=['DELETE'])
def api_delete_recipe(recipe_id):
    user = get_user()
    if not user or not user.is_admin:
        return error('Только администратор может удалять рецепты', 403)

    recipe = rgz_recipes.query.get(recipe_id)
    if recipe is None:
        return error('Рецепт не найден', 404)

    db.session.delete(recipe)
    db.session.commit()
    return '', 204

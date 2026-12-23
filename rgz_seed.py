# -*- coding: utf-8 -*-
"""Заполнение БД РГЗ: администратор и 105 рецептов.

Запуск:  venv/bin/python rgz_seed.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from db import db
from db.models import rgz_users, rgz_recipes, rgz_ingredients
from rgz_data import RECIPES, build_steps
from werkzeug.security import generate_password_hash

ADMIN_LOGIN = 'admin'
ADMIN_PASSWORD = 'Admin_2026'


def seed():
    with app.app_context():
        db.create_all()

        if rgz_users.query.filter_by(login=ADMIN_LOGIN).first() is None:
            db.session.add(rgz_users(
                login=ADMIN_LOGIN,
                password=generate_password_hash(ADMIN_PASSWORD),
                is_admin=True
            ))
            db.session.commit()

        if rgz_recipes.query.count() == 0:
            for i, (title, category, ingredients) in enumerate(RECIPES):
                recipe = rgz_recipes(
                    title=title,
                    category=category,
                    steps='\n'.join(build_steps(category, ingredients)),
                    image='/static/rgz/recipes/dish_%03d.jpg' % (i + 1)
                )
                for name in ingredients:
                    ing = rgz_ingredients.query.filter_by(name=name).first()
                    if ing is None:
                        ing = rgz_ingredients(name=name)
                        db.session.add(ing)
                        db.session.flush()
                    recipe.ingredients.append(ing)
                db.session.add(recipe)
            db.session.commit()

        print('users:', rgz_users.query.count())
        print('recipes:', rgz_recipes.query.count())
        print('ingredients:', rgz_ingredients.query.count())


if __name__ == '__main__':
    seed()

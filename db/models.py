from . import db


class rgz_users(db.Model):
    __tablename__ = 'rgz_users'
    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(30), nullable=False, unique=True)
    password = db.Column(db.String(162), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)


class rgz_ingredients(db.Model):
    __tablename__ = 'rgz_ingredients'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)


class rgz_recipes(db.Model):
    __tablename__ = 'rgz_recipes'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    steps = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(200), nullable=False)
    ingredients = db.relationship('rgz_ingredients', secondary='rgz_recipe_ingredients', backref='recipes')


class rgz_recipe_ingredients(db.Model):
    __tablename__ = 'rgz_recipe_ingredients'
    recipe_id = db.Column(db.Integer, db.ForeignKey('rgz_recipes.id'), primary_key=True)
    ingredient_id = db.Column(db.Integer, db.ForeignKey('rgz_ingredients.id'), primary_key=True)

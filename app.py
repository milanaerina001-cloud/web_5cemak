# -*- coding: utf-8 -*-
from flask import Flask, render_template
from db import db
from rgz import rgz

app = Flask(__name__)
app.secret_key = 'secret-key-web-labs'

db_name = 'erina_milana_orm'
db_user = 'erina_milana_orm'
db_password = '12345'
host_ip = '127.0.0.1'
host_port = 5432

app.config['SQLALCHEMY_DATABASE_URI'] = (
    f'postgresql://{db_user}:{db_password}@{host_ip}:{host_port}/{db_name}'
)

db.init_app(app)
app.register_blueprint(rgz)


@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html')


if __name__ == '__main__':
    app.run(debug=True)

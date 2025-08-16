from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Configuración de base de datos SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///avances.db'
db = SQLAlchemy(app)

# Configuración de login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# Modelo de usuario
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

# Modelo de avances
class Avance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    descripcion = db.Column(db.String(250), nullable=False)
    avance = db.Column(db.Float, nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
@login_required
def index():
    return render_template('index.html', user=current_user)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('Usuario o contraseña incorrectos')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/captura', methods=['GET', 'POST'])
@login_required
def captura():
    if request.method == 'POST':
        descripcion = request.form['descripcion']
        avance = float(request.form['avance'])
        nuevo = Avance(descripcion=descripcion, avance=avance)
        db.session.add(nuevo)
        db.session.commit()
        flash('Avance registrado con éxito')
        return redirect(url_for('captura'))
    return render_template('captura.html')

@app.route('/informes')
@login_required
def informes():
    avances = Avance.query.all()
    return render_template('informes.html', avances=avances)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5000, debug=True)

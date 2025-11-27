from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from datetime import timedelta
db = SQLAlchemy()
def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    app.permanent_session_lifetime = timedelta(minutes=60)
    return app
app = create_app()
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
from functools import wraps
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Debes iniciar sesión para acceder a esa página.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function
@app.route('/')
def root():
    return redirect(url_for('login'))
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email','').strip()
        password = request.form.get('password','')
        if not email or not password:
            flash("Email y contraseña son obligatorios.", "danger")
            return redirect(url_for('login'))
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session.permanent = True
            session['user_id'] = user.id
            session['user_name'] = user.nombre
            flash(f"Bienvenido {user.nombre}!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Credenciales inválidas.", "danger")
            return redirect(url_for('login'))
    return render_template('login.html')
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        nombre = request.form.get('nombre','').strip()
        apellido = request.form.get('apellido','').strip()
        email = request.form.get('email','').strip()
        password = request.form.get('password','')
        confirm = request.form.get('confirm_password','')
        if not (nombre and apellido and email and password and confirm):
            flash("Todos los campos son obligatorios.", "danger")
            return redirect(url_for('register'))
        if len(password) < 8:
            flash("La contraseña debe tener al menos 8 caracteres.", "danger")
            return redirect(url_for('register'))
        if password != confirm:
            flash("Las contraseñas no coinciden.", "danger")
            return redirect(url_for('register'))
        existing = User.query.filter_by(email=email).first()
        if existing:
            flash("Ya existe una cuenta con ese correo.", "danger")
            return redirect(url_for('register'))
        new_user = User(nombre=nombre, apellido=apellido, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash("Cuenta creada. Por favor iniciá sesión.", "success")
        return redirect(url_for('login'))
    return render_template('register.html')
@app.route('/dashboard')
@login_required
def dashboard():
    nombre = session.get('user_name', 'Usuario')
    return render_template('dashboard.html', nombre=nombre)
@app.route('/logout')
def logout():
    session.clear()
    flash("Sesión cerrada.", "info")
    return redirect(url_for('login'))
if __name__ == "__main__":
    app.run(debug=True)

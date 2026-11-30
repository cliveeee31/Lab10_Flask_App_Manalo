import os
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, login_required, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError

from forms import RegisterForm, LoginForm
from models import db, User, Student

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'my-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'  # stored in instance/site.db
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'  # redirect to login if unauthorized


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# Create tables and seed one student (only if it doesn't exist yet)
with app.app_context():
    db.create_all()

    if not Student.query.filter_by(email='mgianclive@gmail.com').first():
        db.session.add(Student(full_name='Gian Manalo', email='mgianclive@gmail.com'))
        db.session.commit()


@app.route('/')
def home():
    return render_template('home.html', name="Gian Manalo", section="BSECE 1A")


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


# Register new user
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash("That email is already registered.")
            return render_template('register.html', form=form)

        hashed_pw = generate_password_hash(form.password.data)
        user = User(email=form.email.data, password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        flash("Registration successful!")
        return redirect(url_for('login'))
    return render_template('register.html', form=form)


# Login existing user
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash("Logged in successfully.")
            return redirect(url_for('students'))
        flash("Invalid email or password.")
    return render_template('login.html', form=form)


# Logout user
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for('home'))


# Display all students
@app.route('/students')
@login_required
def students():
    student_list = Student.query.all()
    return render_template('students.html', students=student_list)


# Add new student
@app.route('/add-student', methods=['POST'])
@login_required
def add_student():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()

    if not name or not email:
        flash("Name and email are required.")
        return redirect(url_for('students'))

    try:
        db.session.add(Student(full_name=name, email=email))
        db.session.commit()
        flash("Student added.")
    except IntegrityError:
        db.session.rollback()
        flash("A student with that email already exists.")
    return redirect(url_for('students'))


# Delete a student (POST only)
@app.route('/delete-student/<int:id>', methods=['POST'])
@login_required
def delete_student(id):
    student = db.get_or_404(Student, id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted.")
    return redirect(url_for('students'))


if __name__ == '__main__':
    app.run(debug=True)
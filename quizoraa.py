from flask import Flask, render_template, redirect, url_for, flash, request, jsonify, session
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
import os
import datetime
from bson import ObjectId
from pymongo import MongoClient

# MongoDB setup
client = MongoClient('mongodb://localhost:27017/')
db = client['quizora']
users = db.users
questions = db.questions
subjects = db.subjects
practice_sessions = db.practice_sessions

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'  # Change this to a secure secret key

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User class
class User:
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.username = user_data['username']
        self.email = user_data['email']
        self.role = user_data['role']
        self.password_hash = user_data['password_hash']

    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_id(self):
        return self.id

@login_manager.user_loader
def load_user(user_id):
    user_data = users.find_one({'_id': ObjectId(user_id)})
    if user_data:
        return User(user_data)
    return None

# Forms
class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Login')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = users.find_one({'username': username.data})
        if user:
            raise ValidationError('Username already taken.')

    def validate_email(self, email):
        user = users.find_one({'email': email.data})
        if user:
            raise ValidationError('Email already registered.')

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif current_user.role == 'teacher':
            return redirect(url_for('teacher_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif current_user.role == 'teacher':
            return redirect(url_for('teacher_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = users.find_one({'email': form.email.data})
        if user and check_password_hash(user['password_hash'], form.password.data):
            user_obj = User(user)
            login_user(user_obj)
            flash(f'Welcome back, {user["username"]}!', 'success')
            
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user['role'] == 'teacher':
                return redirect(url_for('teacher_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        
        flash('Invalid email or password', 'danger')
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = {
            'username': form.username.data,
            'email': form.email.data,
            'password_hash': generate_password_hash(form.password.data),
            'role': 'student'  # Default role is student
        }
        users.insert_one(user)
        flash('Registration successful!', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/admin_dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    
    stats = {
        'total_users': users.count_documents({}),
        'total_teachers': users.count_documents({'role': 'teacher'}),
        'total_students': users.count_documents({'role': 'student'}),
        'total_questions': questions.count_documents({})
    }
    return render_template('admin/dashboard.html', stats=stats)

@app.route('/teacher_dashboard')
@login_required
def teacher_dashboard():
    if current_user.role != 'teacher':
        return redirect(url_for('index'))
    
    total_questions = questions.count_documents({})
    recent_questions = list(questions.find().sort('created_at', -1).limit(5))
    
    return render_template('teacher/dashboard.html', 
                         total_questions=total_questions,
                         recent_questions=recent_questions)

@app.route('/student_dashboard')
@login_required
def student_dashboard():
    if current_user.role != 'student':
        return redirect(url_for('index'))
    
    all_subjects = list(subjects.find())
    
    # Calculate student stats
    stats = {
        'completed_questions': practice_sessions.count_documents({'user_id': str(current_user.id)}),
        'practice_sessions': practice_sessions.count_documents({'user_id': str(current_user.id)}),
        'current_streak': 0  # Implement streak logic later
    }
    
    for subject in all_subjects:
        completed = practice_sessions.count_documents({
            'user_id': str(current_user.id),
            'subject_id': str(subject['_id'])
        })
        subject['completed'] = completed
        
    return render_template('student/dashboard.html', 
                         subjects=all_subjects,
                         stats=stats)

@app.route('/subject_levels/<subject_id>')
@login_required
def subject_levels(subject_id):
    subject = subjects.find_one({'_id': ObjectId(subject_id)})
    if not subject:
        flash('Subject not found', 'error')
        return redirect(url_for('student_dashboard'))

    levels_data = []
    for level in range(1, 6):
        level_questions = questions.count_documents({
            'subject_id': ObjectId(subject_id),
            'level': level
        })
        
        completed_questions = practice_sessions.count_documents({
            'user_id': str(current_user.id),
            'subject_id': str(subject_id),
            'level': level
        })
        
        levels_data.append({
            'level': level,
            'total_questions': level_questions,
            'completed': completed_questions,
            'locked': level > 1 and levels_data[-1]['completed'] < levels_data[-1]['total_questions'] if levels_data else False
        })

    return render_template('subject_levels.html', 
                         subject=subject,
                         levels=levels_data)

@app.route('/practice/<subject_id>/<level>')
@login_required
def practice(subject_id, level):
    level = int(level)
    
    subject = subjects.find_one({'_id': ObjectId(subject_id)})
    if not subject:
        flash('Subject not found', 'error')
        return redirect(url_for('student_dashboard'))

    if level > 1:
        prev_level_completed = practice_sessions.count_documents({
            'user_id': str(current_user.id),
            'subject_id': str(subject_id),
            'level': level - 1
        })
        prev_level_questions = questions.count_documents({
            'subject_id': ObjectId(subject_id),
            'level': level - 1
        })
        
        if prev_level_completed < prev_level_questions:
            flash('Please complete the previous level first', 'warning')
            return redirect(url_for('subject_levels', subject_id=subject_id))

    subject_questions = list(questions.find({
        'subject_id': ObjectId(subject_id),
        'level': level
    }))

    if not subject_questions:
        flash('No questions available for this level', 'warning')
        return redirect(url_for('subject_levels', subject_id=subject_id))

    return render_template('practice.html', 
                         subject=subject,
                         questions=subject_questions,
                         level=level)

@app.route('/add-dcn-questions')
def add_dcn_questions():
    # First check if subject exists
    subject = subjects.find_one({'name': 'Data Communication and Networks'})
    if not subject:
        subject_id = subjects.insert_one({
            'name': 'Data Communication and Networks',
            'description': 'Study of data communication concepts',
            'created_at': datetime.datetime.utcnow()
        }).inserted_id
    else:
        subject_id = subject['_id']

    # DCN questions
    dcn_questions = [
        {
            'text': 'In layer hierarchy, header management is done by:',
            'options': ['Session layer', 'Transport layer', 'Network layer', 'All of the above'],
            'correct_answer': 3,
            'explanation': 'Header management is performed by multiple layers including Session, Transport, and Network layers.',
            'subject_id': subject_id,
            'level': 1
        },
        {
            'text': 'The transmission between a computer and keyboard involves:',
            'options': ['Simplex', 'Half duplex', 'Full duplex', 'Automatic'],
            'correct_answer': 0,
            'explanation': 'Keyboard to computer communication is simplex as data flows in only one direction.',
            'subject_id': subject_id,
            'level': 1
        },
        {
            'text': 'The physical path over which a message travels is called:',
            'options': ['Protocol', 'Medium', 'Path', 'Route'],
            'correct_answer': 1,
            'explanation': 'The physical path or medium is the actual channel through which data travels.',
            'subject_id': subject_id,
            'level': 1
        },
        {
            'text': 'Which of the following is a shared communication channel?',
            'options': ['Bus', 'Ring', 'Star', 'Both A and B'],
            'correct_answer': 3,
            'explanation': 'Both Bus and Ring topologies use shared communication channels.',
            'subject_id': subject_id,
            'level': 1
        },
        {
            'text': 'HFC consists of:',
            'options': ['Fiber cable', 'Coaxial cable', 'Both A and B', 'None of the above'],
            'correct_answer': 2,
            'explanation': 'Hybrid Fiber-Coaxial (HFC) uses both fiber optic and coaxial cables.',
            'subject_id': subject_id,
            'level': 1
        }
    ]

    # Add questions to database
    for question in dcn_questions:
        if not questions.find_one({'text': question['text']}):
            question['created_at'] = datetime.datetime.utcnow()
            questions.insert_one(question)

    flash('Successfully added DCN questions!', 'success')
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)

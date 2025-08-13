from flask import Flask, render_template, redirect, url_for, flash, request, jsonify, session
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField, TextAreaField, RadioField, FieldList
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
import os
import datetime
from dotenv import load_dotenv
from models import User, Subject, Question, PracticeSession, Achievement, Challenge, users
from pymongo import MongoClient
import random
from functools import wraps
from flask import abort
from bson import ObjectId

load_dotenv()

# MongoDB setup
client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'))
db = client['quizora']
questions = db.questions
subjects = db.subjects
practice_sessions = db.practice_sessions
achievements = db.achievements
challenges = db.challenges

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.get(user_id)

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
            raise ValidationError('Username already taken. Please choose another one.')

    def validate_email(self, email):
        user = users.find_one({'email': email.data})
        if user:
            raise ValidationError('Email already registered. Please use another one.')

class TimerForm(FlaskForm):
    timer = SelectField('Timer (seconds)', 
                       choices=[(7200, '2 hours'), (9000, '2.5 hours'), (10800, '3 hours'), (14400, '4 hours')],
                       coerce=int,
                       default=7200)
    submit = SubmitField('Start Practice')

class ChallengeForm(FlaskForm):
    receiver = StringField('Receiver Username', validators=[DataRequired()])
    subject = SelectField('Subject', coerce=str, validators=[DataRequired()])
    submit = SubmitField('Send Challenge')

    def __init__(self, *args, **kwargs):
        super(ChallengeForm, self).__init__(*args, **kwargs)
        self.subject.choices = [(s.id, s.name) for s in Subject.get_all()]

class QuestionForm(FlaskForm):
    text = TextAreaField('Question Text', validators=[DataRequired()])
    level = SelectField('Level', 
                       choices=[(1, 'Level 1'), (2, 'Level 2'), (3, 'Level 3'), 
                               (4, 'Level 4'), (5, 'Level 5')],
                       coerce=int,
                       validators=[DataRequired()])
    subject_id = SelectField('Subject', validators=[DataRequired()])
    explanation = TextAreaField('Explanation', validators=[DataRequired()])

# Role-based access decorators
def admin_or_teacher_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('login'))
        if not (current_user.is_admin() or current_user.is_teacher()):
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_student():
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for('admin_dashboard'))
        elif current_user.is_teacher():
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
        user = User({
            'username': form.username.data,
            'email': form.email.data,
            'password_hash': generate_password_hash(form.password.data),
            'role': 'student'  # Default role is student
        })
        user.save()
        login_user(user)
        flash('Registration successful!', 'success')
        return redirect(url_for('student_dashboard'))
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    subjects = Subject.get_all()
    
    # Add completed and total questions information to each subject
    for subject in subjects:
        # Get all questions for this subject
        all_questions = Question.get_by_subject(subject.id)
        subject.total_questions = len(all_questions)
        
        # Get completed questions for this subject
        completed_questions = PracticeSession.get_completed_questions(current_user.id, subject.id)
        subject.completed_questions = len(completed_questions)
    
    return render_template('dashboard.html', 
                         subjects=subjects,
                         Question=Question,
                         PracticeSession=PracticeSession)

@app.route('/adventure_subjects')
@login_required
def adventure_subjects():
    subjects = Subject.get_all()
    
    # Add completed and total questions information to each subject
    for subject in subjects:
        # Get all questions for this subject
        all_questions = Question.get_by_subject(subject.id)
        subject.total_questions = len(all_questions)
        
        # Get completed questions for this subject
        completed_questions = PracticeSession.get_completed_questions(current_user.id, subject.id)
        subject.completed_questions = len(completed_questions)
        
        # Calculate completed levels (assuming 5 questions per level)
        subject.completed_levels = min(5, subject.completed_questions // 5)
    
    return render_template('adventure_subjects.html', subjects=subjects)

@app.route('/subject_levels/<subject_id>')
@login_required
def subject_levels(subject_id):
    subject = subjects.find_one({'_id': ObjectId(subject_id)})
    if not subject:
        flash('Subject not found', 'error')
        return redirect(url_for('student_dashboard'))

    levels_data = []
    previous_completed = True  # First level starts unlocked
    
    for level in range(1, 6):  # 5 levels
        # Get questions for this level
        level_questions = questions.count_documents({
            'subject_id': ObjectId(subject_id),
            'level': level
        })
        
        # Get completed questions for this level
        completed_questions = practice_sessions.count_documents({
            'user_id': str(current_user.id),
            'subject_id': str(subject_id),
            'level': level,
            'score': {'$gt': 0}  # Only count sessions where they got points
        })
        
        # A level is locked if the previous level isn't completed
        # (except for level 1 which is always unlocked)
        is_locked = level > 1 and not previous_completed
        
        level_data = {
            'level': level,
            'total_questions': level_questions,
            'completed': completed_questions,
            'locked': is_locked
        }
        levels_data.append(level_data)
        
        # Update previous_completed for next iteration
        # Consider a level completed if they've completed all questions
        previous_completed = completed_questions >= level_questions

    return render_template('subject_levels.html', 
                         subject=subject,
                         levels=levels_data)

@app.route('/practice-dashboard')
@login_required
def practice_dashboard():
    # Get practice statistics
    practice_stats = {}
    for set_num in range(1, 6):
        set_stats = practice_sessions.find_one({
            'user_id': str(current_user.id),
            'set_number': set_num,
            'type': 'practice_set'
        }, sort=[('date', -1)])
        
        if set_stats:
            completion_percentage = (set_stats.get('score', 0) / (set_stats.get('total_questions', 50) * 2)) * 100
            practice_stats[set_num] = {
                'completion_percentage': round(completion_percentage, 1),
                'score': set_stats.get('score', 0)
            }

    # Calculate average and highest scores
    all_scores = [stats.get('completion_percentage', 0) for stats in practice_stats.values()]
    average_score = round(sum(all_scores) / len(all_scores), 1) if all_scores else 0
    highest_score = round(max(all_scores), 1) if all_scores else 0

    return render_template('student/practice.html',
                         practice_stats=practice_stats,
                         average_score=average_score,
                         highest_score=highest_score)

@app.route('/practice/<subject_id>/<level>')
@login_required
def practice(subject_id, level):
    level = int(level)
    
    # Get subject
    subject = subjects.find_one({'_id': ObjectId(subject_id)})
    if not subject:
        flash('Subject not found', 'error')
        return redirect(url_for('student_dashboard'))

    # Get questions for this level
    subject_questions = list(questions.find({
        'subject_id': ObjectId(subject_id),
        'level': level
    }))

    if not subject_questions:
        flash('No questions available for this level', 'warning')
        return redirect(url_for('subject_levels', subject_id=subject_id))

    # Initialize or get current question from session
    if 'current_question' not in session:
        session['current_question'] = 0
        session['quiz_questions'] = [str(q['_id']) for q in subject_questions]
        session['correct_answers'] = 0
        session['total_answered'] = 0
        session['current_streak'] = 0
        session['max_streak'] = 0
        session['correct_questions'] = []  # Track which questions were answered correctly

    current_idx = session['current_question']
    total_questions = len(subject_questions)

    # If we've reached the end of questions, show results
    if current_idx >= total_questions:
        score = session['correct_answers'] * 2  # 2 points per correct answer
        total_possible = total_questions * 2
        correct_count = len(session.get('correct_questions', []))
        max_streak = session.get('max_streak', 0)
        
        # Calculate percentage
        percentage = (score / total_possible) * 100
        
        # Determine performance level
        if percentage >= 90:
            performance = "Excellent"
        elif percentage >= 75:
            performance = "Good"
        elif percentage >= 60:
            performance = "Fair"
        else:
            performance = "Needs Improvement"
        
        # Save practice session
        practice_session = {
            'user_id': str(current_user.id),
            'subject_id': str(subject_id),
            'level': level,
            'score': score,
            'total_questions': total_questions,
            'correct_answers': correct_count,
            'completed_questions': session.get('completed_questions', []),
            'max_streak': max_streak,
            'performance': performance,
            'date': datetime.datetime.utcnow()
        }
        practice_sessions.insert_one(practice_session)
        
        # Clear session data
        session.pop('current_question', None)
        session.pop('quiz_questions', None)
        session.pop('correct_answers', None)
        session.pop('total_answered', None)
        session.pop('current_streak', None)
        session.pop('max_streak', None)
        session.pop('correct_questions', None)
        
        return render_template('quiz_complete.html',
                             score=score,
                             total_possible=total_possible,
                             correct_count=correct_count,
                             total_questions=total_questions,
                             max_streak=max_streak,
                             percentage=percentage,
                             performance=performance,
                             subject=subject,
                             level=level)

    # Continue with current question...
    current_question = subject_questions[current_idx]
    return render_template('quiz.html', 
                         subject=subject,
                         question=current_question,
                         current_question=current_idx + 1,
                         total_questions=total_questions,
                         level=level,
                         current_streak=session.get('current_streak', 0),
                         max_streak=session.get('max_streak', 0))

@app.route('/practice/start/<subject_id>/<level>')
@login_required
def start_practice(subject_id, level):
    questions = Question.get_by_subject_and_level(subject_id, int(level))
    if not questions:
        flash('No questions available for this level.', 'warning')
        return redirect(url_for('subject_levels', subject_id=subject_id))
    
    # Get timer setting from session or use default
    timer = session.get('timer', 60)
    
    return render_template('quiz.html', 
                         questions=questions, 
                         subject_id=subject_id, 
                         level=level,
                         timer=timer)

@app.route('/practice/next_question/<subject_id>/<level>')
@login_required
def next_question(subject_id, level):
    if 'current_question' in session:
        session['current_question'] += 1
    return redirect(url_for('practice', subject_id=subject_id, level=level))

@app.route('/practice/increment_question', methods=['POST'])
@login_required
def increment_question():
    if 'current_question' in session:
        session['current_question'] += 1
    return jsonify({'success': True})

@app.route('/practice/check_answer', methods=['POST'])
@login_required
def check_answer():
    data = request.get_json()
    question_id = data.get('question_id')
    answer = data.get('answer')
    
    question = questions.find_one({'_id': ObjectId(question_id)})
    is_correct = question['correct_answer'] == answer
    
    # Update session stats
    if 'correct_answers' in session:
        if is_correct:
            session['correct_answers'] += 1
            session['current_streak'] = session.get('current_streak', 0) + 1
            session['max_streak'] = max(session.get('max_streak', 0), session['current_streak'])
            if 'correct_questions' not in session:
                session['correct_questions'] = []
            session['correct_questions'].append(str(question_id))
        else:
            session['current_streak'] = 0
        session['total_answered'] += 1
    
    # Store the completed question
    if 'completed_questions' not in session:
        session['completed_questions'] = []
    if str(question_id) not in session['completed_questions']:
        session['completed_questions'].append(str(question_id))
    
    return jsonify({
        'correct': is_correct,
        'explanation': question['explanation'],
        'current_streak': session.get('current_streak', 0),
        'max_streak': session.get('max_streak', 0)
    })

@app.route('/practice/results', methods=['POST'])
@login_required
def practice_results():
    data = request.get_json()
    subject_id = data.get('subject_id')
    level = data.get('level')
    score = data.get('score')
    total_questions = data.get('total_questions')
    
    # Get completed questions from session
    completed_questions = session.get('completed_questions', [])
    
    session_data = PracticeSession({
        'user_id': current_user.id,
        'subject_id': subject_id,
        'level': level,
        'score': score,
        'total_questions': total_questions,
        'completed_questions': completed_questions
    })
    session_data.save()
    
    # Clear session data
    session.pop('completed_questions', None)
    session.pop('timer', None)
    
    percentage = (score / (total_questions * 2)) * 100
    
    # Check for achievements
    check_achievements(current_user.id, subject_id, score, total_questions)
    
    return render_template('practice_results.html',
                         score=score,
                         total_questions=total_questions,
                         percentage=percentage)

def check_achievements(user_id, subject_id, score, total_questions):
    # Calculate percentage
    percentage = (score / (total_questions * 2)) * 100
    
    # Check for high score achievement
    if percentage >= 90:
        achievement = Achievement({
            'user_id': user_id,
            'name': 'High Scorer',
            'description': f'Achieved {percentage:.0f}% in a quiz!'
        })
        achievement.save()
    
    # Check for subject mastery
    completed_questions = PracticeSession.get_completed_questions(user_id, subject_id)
    all_questions = Question.get_by_subject(subject_id)
    
    if len(completed_questions) >= len(all_questions) * 0.8:  # 80% of questions completed
        achievement = Achievement({
            'user_id': user_id,
            'name': 'Subject Master',
            'description': f'Completed 80% of questions in {Subject.get(subject_id).name}'
        })
        achievement.save()

@app.route('/achieve')
@login_required
def achieve():
    practice_sessions = PracticeSession.get_user_sessions(current_user.id)
    achievements = Achievement.get_user_achievements(current_user.id)
    return render_template('achieve.html', 
                         practice_sessions=practice_sessions,
                         achievements=achievements)

@app.route('/compete')
@login_required
def compete():
    form = ChallengeForm()
    challenges_received = Challenge.get_received_challenges(current_user.id)
    challenges_sent = Challenge.get_sent_challenges(current_user.id)
    return render_template('compete.html', 
                         form=form,
                         challenges_received=challenges_received,
                         challenges_sent=challenges_sent)

@app.route('/compete/send_challenge', methods=['POST'])
@login_required
def send_challenge():
    form = ChallengeForm()
    
    if form.validate_on_submit():
        # Find the receiver by username
        receiver = User.get_by_username(form.receiver.data)
        
        if not receiver:
            flash('User not found.', 'danger')
            return redirect(url_for('compete'))
        
        if receiver.id == current_user.id:
            flash('You cannot challenge yourself.', 'danger')
            return redirect(url_for('compete'))
        
        # Create the challenge
        challenge = Challenge({
            'sender_id': current_user.id,
            'receiver_id': receiver.id,
            'subject_id': form.subject.data,
            'status': 'pending',
            'date_sent': datetime.utcnow()
        })
        challenge.save()
        
        flash('Challenge sent successfully!', 'success')
        return redirect(url_for('compete'))
    
    return redirect(url_for('compete'))

@app.route('/compete/respond/<challenge_id>/<action>')
@login_required
def respond_to_challenge(challenge_id, action):
    challenge = Challenge.get(challenge_id)
    
    if not challenge or str(challenge.receiver_id) != current_user.id:
        flash('Challenge not found.', 'danger')
        return redirect(url_for('compete'))
    
    if challenge.status != 'pending':
        flash('This challenge has already been responded to.', 'warning')
        return redirect(url_for('compete'))
    
    if action == 'accept':
        challenge.status = 'accepted'
        challenge.save()
        flash('Challenge accepted!', 'success')
        return redirect(url_for('challenge_quiz', challenge_id=challenge_id))
    elif action == 'decline':
        challenge.status = 'declined'
        challenge.save()
        flash('Challenge declined.', 'info')
    
    return redirect(url_for('compete'))

@app.route('/compete/quiz/<challenge_id>')
@login_required
def challenge_quiz(challenge_id):
    challenge = Challenge.get(challenge_id)
    
    if not challenge or challenge.status != 'accepted':
        flash('Challenge not found or not accepted.', 'danger')
        return redirect(url_for('compete'))
    
    # Check if the current user is either the sender or receiver
    if str(challenge.sender_id) != current_user.id and str(challenge.receiver_id) != current_user.id:
        flash('You are not authorized to take this challenge.', 'danger')
        return redirect(url_for('compete'))
    
    # Get questions for the challenge
    questions = Question.get_by_subject_and_level(challenge.subject_id, 1)
    
    if not questions:
        flash('No questions available for this challenge.', 'warning')
        return redirect(url_for('compete'))
    
    return render_template('challenge_quiz.html',
                          challenge=challenge,
                          questions=questions)

@app.route('/compete/submit/<challenge_id>', methods=['POST'])
@login_required
def submit_challenge(challenge_id):
    challenge = Challenge.get(challenge_id)
    
    if not challenge or challenge.status != 'accepted':
        flash('Challenge not found or not accepted.', 'danger')
        return redirect(url_for('compete'))
    
    # Check if the current user is either the sender or receiver
    if str(challenge.sender_id) != current_user.id and str(challenge.receiver_id) != current_user.id:
        flash('You are not authorized to submit this challenge.', 'danger')
        return redirect(url_for('compete'))
    
    data = request.get_json()
    score = data.get('score')
    
    # Update the challenge with the score
    if str(challenge.sender_id) == current_user.id:
        challenge.sender_score = score
    else:
        challenge.receiver_score = score
    
    # Check if both players have submitted their scores
    if challenge.sender_score is not None and challenge.receiver_score is not None:
        challenge.status = 'completed'
        
        # Determine the winner
        if challenge.sender_score > challenge.receiver_score:
            challenge.winner_id = challenge.sender_id
        elif challenge.receiver_score > challenge.sender_score:
            challenge.winner_id = challenge.receiver_id
        else:
            challenge.winner_id = None  # Draw
    
    challenge.save()
    
    return jsonify({'success': True})

@app.route('/learn_game/<subject_id>/<int:level>')
@login_required
def learn_game(subject_id, level):
    subject = Subject.get(subject_id)
    if not subject:
        flash('Subject not found.', 'error')
        return redirect(url_for('adventure_subjects'))
    
    # Get questions for this subject and level
    questions = Question.get_by_subject_and_level(subject_id, level)
    
    if not questions:
        flash('No questions available for this level.', 'error')
        return redirect(url_for('adventure_subjects'))
    
    # Serialize questions for JavaScript
    serialized_questions = [{
        'text': q.text,
        'options': q.options,
        'correct_option': q.correct_answer,
        'explanation': q.explanation
    } for q in questions]
    
    return render_template('learn_game_cyberpunk.html', 
                         subject=subject, 
                         level=level, 
                         questions=serialized_questions)

@app.route('/learn_game/complete', methods=['POST'])
@login_required
def complete_game():
    data = request.get_json()
    subject_id = data.get('subject_id')
    level = data.get('level')
    score = data.get('score')
    
    # Create a practice session
    session_data = PracticeSession({
        'user_id': current_user.id,
        'subject_id': subject_id,
        'level': level,
        'score': score,
        'total_questions': len(data.get('questions', [])),
        'completed_questions': [q.get('id') for q in data.get('questions', []) if q.get('correct')]
    })
    session_data.save()
    
    # Check for achievements
    check_achievements(current_user.id, subject_id, score, len(data.get('questions', [])))
    
    return jsonify({
        'success': True,
        'message': 'Game completed successfully!'
    })

@app.route('/practice/sets')
@login_required
def practice_sets():
    # Get all practice sets
    practice_sets = []
    for i in range(1, 6):  # 5 practice sets
        set_data = {
            'id': i,
            'number': i,
            'title': f'Practice Set {i}',
            'total_questions': 50,  # 10 questions per subject * 5 subjects
            'completed_questions': 0,
            'completed': False,
            'score': 0
        }
        practice_sets.append(set_data)
    
    # Calculate stats
    total_practice_sets = len(practice_sets)
    average_score = 0  # TODO: Calculate from database
    highest_score = 0  # TODO: Calculate from database
    
    return render_template('practice_sets.html', 
                         practice_sets=practice_sets,
                         total_practice_sets=total_practice_sets,
                         average_score=average_score,
                         highest_score=highest_score)

@app.route('/practice/set/<int:set_number>')
@login_required
def practice_set(set_number):
    if set_number < 1 or set_number > 5:
        flash('Invalid practice set', 'error')
        return redirect(url_for('practice_dashboard'))

    # Get timer from query parameter (default to 2 hours)
    timer = int(request.args.get('timer', 7200))

    # Get 10 questions from each subject
    all_questions = []
    all_subjects = list(subjects.find())
    
    for subject in all_subjects:
        subject_questions = list(questions.find({
            'subject_id': subject['_id']
        }).limit(10))
        
        for q in subject_questions:
            q['subject_name'] = subject['name']
            all_questions.append(q)

    # Shuffle questions
    random.shuffle(all_questions)

    # Store session data
    session['practice_set'] = {
        'set_number': set_number,
        'questions': [str(q['_id']) for q in all_questions],
        'current_question': 0,
        'start_time': datetime.datetime.utcnow().timestamp(),
        'timer': timer,
        'answers': {}
    }

    return render_template('practice_set.html',
                         set_number=set_number,
                         questions=all_questions,
                         timer=timer)

@app.route('/practice/set/submit', methods=['POST'])
@login_required
def submit_practice_set():
    if 'practice_set' not in session:
        return redirect(url_for('practice_dashboard'))

    data = request.get_json()
    answers = data.get('answers', {})
    
    # Calculate score
    score = 0
    total_questions = len(session['practice_set']['questions'])
    
    for q_id, answer in answers.items():
        question = questions.find_one({'_id': ObjectId(q_id)})
        if question and question['correct_answer'] == answer:
            score += 2  # 2 points per correct answer

    # Save practice session
    practice_session = {
        'user_id': str(current_user.id),
        'set_number': session['practice_set']['set_number'],
        'type': 'practice_set',
        'score': score,
        'total_questions': total_questions,
        'answers': answers,
        'timer_duration': session['practice_set']['timer'],
        'completion_time': datetime.datetime.utcnow().timestamp() - session['practice_set']['start_time'],
        'date': datetime.datetime.utcnow()
    }
    
    practice_sessions.insert_one(practice_session)
    
    # Clear session data
    session.pop('practice_set', None)
    
    return jsonify({
        'success': True,
        'score': score,
        'total': total_questions * 2
    })

@app.route('/submit_practice_feedback', methods=['POST'])
@login_required
def submit_practice_feedback():
    data = request.get_json()
    
    set_id = data.get('set_id')
    difficulty = data.get('difficulty')
    enjoyment = data.get('enjoyment')
    comments = data.get('comments')
    
    # TODO: Save feedback to database
    # For now, just return success
    return jsonify({
        'success': True
    })

@app.route('/student/feedback', methods=['GET', 'POST'])
@login_required
@student_required
def submit_feedback():
    if request.method == 'POST':
        feedback = {
            'user_id': ObjectId(current_user.id),
            'content': request.form.get('content'),
            'created_at': datetime.datetime.utcnow()
        }
        db.feedback.insert_one(feedback)
        flash('Thank you for your feedback!', 'success')
        return redirect(url_for('student_dashboard'))
    return render_template('student/feedback.html')

# Admin routes
@app.route('/admin_dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    
    # Admin stats
    stats = {
        'total_users': users.count_documents({}),
        'total_teachers': users.count_documents({'role': 'teacher'}),
        'total_students': users.count_documents({'role': 'student'}),
        'total_questions': questions.count_documents({})
    }
    return render_template('admin/dashboard.html', stats=stats)

@app.route('/admin/users')
@login_required
@admin_or_teacher_required
def manage_users():
    user_list = list(users.find())
    return render_template('admin/users.html', users=user_list)

@app.route('/admin/users/add', methods=['POST'])
@login_required
@admin_or_teacher_required
def add_user():
    try:
        # Get form data
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')

        # Validate data
        if not all([username, email, password, role]):
            flash('All fields are required.', 'danger')
            return redirect(url_for('manage_users'))

        # Check if username or email already exists
        if users.find_one({'$or': [{'username': username}, {'email': email}]}):
            flash('Username or email already exists.', 'danger')
            return redirect(url_for('manage_users'))

        # Create new user
        new_user = {
            'username': username,
            'email': email,
            'password_hash': generate_password_hash(password),
            'role': role,
            'is_active': True
        }
        users.insert_one(new_user)
        flash('User added successfully!', 'success')

    except Exception as e:
        flash('Error adding user.', 'danger')

    return redirect(url_for('manage_users'))

@app.route('/admin/users/edit/<user_id>', methods=['POST'])
@login_required
@admin_or_teacher_required
def edit_user(user_id):
    try:
        # Get form data
        username = request.form.get('username')
        email = request.form.get('email')
        role = request.form.get('role')
        is_active = 'is_active' in request.form

        # Validate data
        if not all([username, email, role]):
            flash('All fields are required.', 'danger')
            return redirect(url_for('manage_users'))

        # Check if username or email already exists for other users
        existing_user = users.find_one({
            '$and': [
                {'_id': {'$ne': ObjectId(user_id)}},
                {'$or': [{'username': username}, {'email': email}]}
            ]
        })
        if existing_user:
            flash('Username or email already exists.', 'danger')
            return redirect(url_for('manage_users'))

        # Update user
        users.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {
                'username': username,
                'email': email,
                'role': role,
                'is_active': is_active
            }}
        )
        flash('User updated successfully!', 'success')

    except Exception as e:
        flash('Error updating user.', 'danger')

    return redirect(url_for('manage_users'))

@app.route('/admin/users/delete/<user_id>', methods=['POST'])
@login_required
@admin_or_teacher_required
def delete_user(user_id):
    try:
        # Check if user exists and is not an admin
        user = users.find_one({'_id': ObjectId(user_id)})
        if not user:
            flash('User not found.', 'danger')
            return redirect(url_for('manage_users'))

        if user.get('role') == 'admin':
            flash('Cannot delete admin users.', 'danger')
            return redirect(url_for('manage_users'))

        # Delete user
        users.delete_one({'_id': ObjectId(user_id)})
        flash('User deleted successfully!', 'success')

    except Exception as e:
        flash('Error deleting user.', 'danger')

    return redirect(url_for('manage_users'))

@app.route('/admin/subjects')
@login_required
@admin_or_teacher_required
def manage_subjects():
    # Get all subjects and count their questions
    subject_list = list(subjects.find())
    for subject in subject_list:
        subject['question_count'] = questions.count_documents({'subject_id': subject['_id']})
        # Set default is_active if it doesn't exist
        if 'is_active' not in subject:
            subject['is_active'] = True
    
    return render_template('admin/subjects.html', subjects=subject_list)

@app.route('/admin/subjects/add', methods=['POST'])
@login_required
@admin_or_teacher_required
def add_subject():
    try:
        # Get form data
        name = request.form.get('name')
        description = request.form.get('description', '')

        # Validate data
        if not name:
            flash('Subject name is required.', 'danger')
            return redirect(url_for('manage_subjects'))

        # Check if subject name already exists
        if subjects.find_one({'name': name}):
            flash('Subject name already exists.', 'danger')
            return redirect(url_for('manage_subjects'))

        # Create new subject
        new_subject = {
            'name': name,
            'description': description,
            'is_active': True
        }
        subjects.insert_one(new_subject)
        flash('Subject added successfully!', 'success')

    except Exception as e:
        flash('Error adding subject.', 'danger')

    return redirect(url_for('manage_subjects'))

@app.route('/admin/subjects/edit/<subject_id>', methods=['POST'])
@login_required
@admin_or_teacher_required
def edit_subject(subject_id):
    try:
        # Get form data
        name = request.form.get('name')
        description = request.form.get('description', '')
        is_active = 'is_active' in request.form

        # Validate data
        if not name:
            flash('Subject name is required.', 'danger')
            return redirect(url_for('manage_subjects'))

        # Check if subject name already exists for other subjects
        existing_subject = subjects.find_one({
            '$and': [
                {'_id': {'$ne': ObjectId(subject_id)}},
                {'name': name}
            ]
        })
        if existing_subject:
            flash('Subject name already exists.', 'danger')
            return redirect(url_for('manage_subjects'))

        # Update subject
        subjects.update_one(
            {'_id': ObjectId(subject_id)},
            {'$set': {
                'name': name,
                'description': description,
                'is_active': is_active
            }}
        )
        flash('Subject updated successfully!', 'success')

    except Exception as e:
        flash('Error updating subject.', 'danger')

    return redirect(url_for('manage_subjects'))

@app.route('/admin/subjects/delete/<subject_id>', methods=['POST'])
@login_required
@admin_or_teacher_required
def delete_subject(subject_id):
    try:
        # Check if subject exists
        subject = subjects.find_one({'_id': ObjectId(subject_id)})
        if not subject:
            flash('Subject not found.', 'danger')
            return redirect(url_for('manage_subjects'))

        # Delete all questions associated with this subject
        questions.delete_many({'subject_id': ObjectId(subject_id)})
        
        # Delete the subject
        subjects.delete_one({'_id': ObjectId(subject_id)})
        flash('Subject and associated questions deleted successfully!', 'success')

    except Exception as e:
        flash('Error deleting subject.', 'danger')

    return redirect(url_for('manage_subjects'))

# Teacher routes
@app.route('/teacher_dashboard')
@login_required
def teacher_dashboard():
    if current_user.role != 'teacher':
        return redirect(url_for('index'))
    
    # Teacher stats
    stats = {
        'total_questions': questions.count_documents({}),
        'total_subjects': subjects.count_documents({}),
        'recent_questions': list(questions.find().sort('created_at', -1).limit(5))
    }
    return render_template('teacher/dashboard.html', stats=stats)

@app.route('/admin/questions')
@login_required
@admin_or_teacher_required
def manage_questions():
    # Get all questions and subjects
    question_list = list(questions.find())
    subject_list = list(subjects.find())
    
    # Convert ObjectId to string for subject_id in questions
    for question in question_list:
        question['subject_id'] = str(question['subject_id'])
        # Get subject name for each question
        subject = next((s for s in subject_list if str(s['_id']) == question['subject_id']), None)
        question['subject_name'] = subject['name'] if subject else 'Unknown Subject'
    
    return render_template('admin/questions.html',
                         questions=question_list,
                         subjects=subject_list)

@app.route('/admin/questions/add', methods=['GET', 'POST'])
@login_required
@admin_or_teacher_required
def add_question():
    if request.method == 'POST':
        try:
            # Get form data
            new_question = {
                'subject_id': ObjectId(request.form.get('subject_id')),
                'level': int(request.form.get('level')),
                'text': request.form.get('text'),
                'options': request.form.getlist('options[]'),
                'correct_answer': int(request.form.get('correct_answer')),
                'explanation': request.form.get('explanation')
            }
            
            # Validate the data
            if not new_question['text'] or not new_question['options']:
                flash('Question text and options are required.', 'danger')
                return redirect(url_for('add_question'))
            
            if len(new_question['options']) < 2:
                flash('At least two options are required.', 'danger')
                return redirect(url_for('add_question'))
            
            if new_question['correct_answer'] >= len(new_question['options']):
                flash('Invalid correct answer selected.', 'danger')
                return redirect(url_for('add_question'))
            
            # Insert the question
            questions.insert_one(new_question)
            flash('Question added successfully!', 'success')
            return redirect(url_for('manage_questions'))
            
        except Exception as e:
            flash('Error adding question. Please try again.', 'danger')
            return redirect(url_for('add_question'))
    
    # GET request - show the form
    subject_list = list(subjects.find())
    return render_template('admin/add_question.html', subjects=subject_list)

@app.route('/admin/edit_question/<question_id>', methods=['GET', 'POST'])
@login_required
@admin_or_teacher_required
def edit_question(question_id):
    # Get the question from database
    question = questions.find_one({'_id': ObjectId(question_id)})
    if not question:
        flash('Question not found', 'error')
        return redirect(url_for('manage_questions'))

    # Get all subjects for the dropdown
    all_subjects = list(subjects.find())
    
    # Create form and set choices for subject dropdown
    form = QuestionForm()
    form.subject_id.choices = [(str(s['_id']), s['name']) for s in all_subjects]

    if request.method == 'GET':
        # Pre-populate form with existing data
        form.text.data = question.get('text', '')
        form.level.data = question.get('level', 1)
        form.subject_id.data = str(question.get('subject_id', ''))
        form.explanation.data = question.get('explanation', '')

    if form.validate_on_submit():
        try:
            # Update question in database
            updated_question = {
                'subject_id': ObjectId(form.subject_id.data),
                'level': form.level.data,
                'text': form.text.data,
                'options': request.form.getlist('options[]'),
                'correct_answer': int(request.form.get('correct_answer', 0)),
                'explanation': form.explanation.data,
                'updated_at': datetime.datetime.utcnow()
            }
            
            questions.update_one(
                {'_id': ObjectId(question_id)},
                {'$set': updated_question}
            )
            
            flash('Question updated successfully', 'success')
            return redirect(url_for('manage_questions'))
            
        except Exception as e:
            flash(f'Error updating question: {str(e)}', 'error')

    return render_template('admin/edit_question.html', 
                         form=form,
                         question=question,
                         subjects=all_subjects)

@app.route('/admin/questions/delete/<question_id>', methods=['POST'])
@login_required
@admin_or_teacher_required
def delete_question(question_id):
    try:
        # Delete the question
        result = questions.delete_one({'_id': ObjectId(question_id)})
        if result.deleted_count > 0:
            flash('Question deleted successfully!', 'success')
        else:
            flash('Question not found.', 'danger')
    except Exception as e:
        flash('Error deleting question.', 'danger')
    
    return redirect(url_for('manage_questions'))

# Student routes
@app.route('/student_dashboard')
@login_required
def student_dashboard():
    if current_user.role != 'student':
        return redirect(url_for('index'))
    
    # Get all subjects
    all_subjects = list(subjects.find())
    
    # Calculate student stats
    stats = {
        'completed_questions': practice_sessions.count_documents({'user_id': str(current_user.id)}),
        'practice_sessions': practice_sessions.count_documents({'user_id': str(current_user.id)}),
        'current_streak': 0,  # You can implement streak logic later
        'total_subjects': len(all_subjects)
    }
    
    # Get student's progress for each subject
    for subject in all_subjects:
        completed = practice_sessions.count_documents({
            'user_id': str(current_user.id),
            'subject_id': str(subject['_id'])
        })
        subject['completed'] = completed
        
    return render_template('student/dashboard.html', 
                         subjects=all_subjects,
                         stats=stats)

@app.route('/add-dcn-level1-questions')
@login_required
def add_dcn_level1_questions():
    # First, ensure the Data Communication and Networks subject exists
    subject = subjects.find_one({'name': 'Data Communication and Networks'})
    if not subject:
        subject_id = subjects.insert_one({
            'name': 'Data Communication and Networks',
            'description': 'Learn about computer networks, data communication protocols, and networking technologies.',
            'created_at': datetime.datetime.utcnow()
        }).inserted_id
    else:
        subject_id = subject['_id']

    # Level 1 questions
    level_1_questions = [
        {
            'text': 'In layer hierarchy, what is the role of header management?',
            'options': [
                'Headers are added and removed in the same layer',
                'Headers are added in one layer and removed in another layer',
                'Headers are neither added nor removed',
                'Headers are only added but never removed'
            ],
            'correct_answer': 1,  # Index of correct option (0-based)
            'explanation': 'Headers are added in one layer and removed in the corresponding layer at the receiving end.',
            'level': 1,
            'subject_id': subject_id,
            'created_at': datetime.datetime.utcnow()
        },
        {
            'text': 'What type of transmission occurs between a computer and keyboard?',
            'options': [
                'Simplex',
                'Half-duplex',
                'Full-duplex',
                'Automatic'
            ],
            'correct_answer': 0,
            'explanation': 'Keyboard to computer communication is one-way (simplex) as data only flows from keyboard to computer.',
            'level': 1,
            'subject_id': subject_id,
            'created_at': datetime.datetime.utcnow()
        },
        {
            'text': 'Messages travel from source to destination through what?',
            'options': [
                'Physical path',
                'Logical path',
                'Both physical and logical path',
                'Neither physical nor logical path'
            ],
            'correct_answer': 2,
            'explanation': 'Messages travel through both physical and logical paths - physical for actual transmission and logical for routing.',
            'level': 1,
            'subject_id': subject_id,
            'created_at': datetime.datetime.utcnow()
        },
        {
            'text': 'What is a shared communication channel called?',
            'options': [
                'Link',
                'Medium',
                'Cable',
                'Connection'
            ],
            'correct_answer': 1,
            'explanation': 'A shared communication channel is called a medium, which can be wired or wireless.',
            'level': 1,
            'subject_id': subject_id,
            'created_at': datetime.datetime.utcnow()
        },
        {
            'text': 'Which of these is not a component of HFC?',
            'options': [
                'Fiber nodes',
                'Coaxial cable',
                'Optical fiber',
                'Twisted pair'
            ],
            'correct_answer': 3,
            'explanation': 'HFC (Hybrid Fiber-Coaxial) uses fiber nodes, coaxial cable, and optical fiber. Twisted pair is not a component.',
            'level': 1,
            'subject_id': subject_id,
            'created_at': datetime.datetime.utcnow()
        }
    ]

    # Add questions if they don't already exist
    questions_added = 0
    for question in level_1_questions:
        # Check if question already exists
        existing = questions.find_one({
            'text': question['text'],
            'subject_id': subject_id,
            'level': 1
        })
        
        if not existing:
            questions.insert_one(question)
            questions_added += 1

    return f"""
    <h1>DCN Level 1 Questions Added</h1>
    <p>Added {questions_added} new questions to Level 1.</p>
    <p>You can now:</p>
    <ul>
        <li><a href="{url_for('student_dashboard')}">Go to Dashboard</a></li>
        <li><a href="{url_for('subject_levels', subject_id=str(subject_id))}">View Subject Levels</a></li>
    </ul>
    """

@app.route('/view/feedback')
@login_required
def view_feedback():
    return redirect(url_for('teacher_dashboard'))

@app.route('/fix-everything')
def fix_everything():
    try:
        # 1. Create subject if it doesn't exist
        subject = subjects.find_one({'name': 'Data Communication and Networks'})
        if not subject:
            subject_id = subjects.insert_one({
                'name': 'Data Communication and Networks',
                'description': 'Study of data communication concepts and networking technologies',
                'created_at': datetime.datetime.utcnow()
            }).inserted_id
        else:
            subject_id = subject['_id']

        # 2. Add DCN questions
        dcn_questions = [
            {
                'text': 'In layer hierarchy, header management is done by:',
                'options': ['Session layer', 'Transport layer', 'Network layer', 'All of the above'],
                'correct_answer': 3,
                'explanation': 'Header management is performed by multiple layers including Session, Transport, and Network layers.',
                'subject_id': subject_id,
                'level': 1,
                'created_at': datetime.datetime.utcnow()
            },
            {
                'text': 'The transmission between a computer and keyboard involves:',
                'options': ['Simplex', 'Half duplex', 'Full duplex', 'Automatic'],
                'correct_answer': 0,
                'explanation': 'Keyboard to computer communication is simplex as data flows in only one direction.',
                'subject_id': subject_id,
                'level': 1,
                'created_at': datetime.datetime.utcnow()
            },
            {
                'text': 'The physical path over which a message travels is called:',
                'options': ['Protocol', 'Medium', 'Path', 'Route'],
                'correct_answer': 1,
                'explanation': 'The physical path or medium is the actual channel through which data travels.',
                'subject_id': subject_id,
                'level': 1,
                'created_at': datetime.datetime.utcnow()
            },
            {
                'text': 'Which of the following is a shared communication channel?',
                'options': ['Bus', 'Ring', 'Star', 'Both A and B'],
                'correct_answer': 3,
                'explanation': 'Both Bus and Ring topologies use shared communication channels.',
                'subject_id': subject_id,
                'level': 1,
                'created_at': datetime.datetime.utcnow()
            },
            {
                'text': 'HFC consists of:',
                'options': ['Fiber cable', 'Coaxial cable', 'Both A and B', 'None of the above'],
                'correct_answer': 2,
                'explanation': 'Hybrid Fiber-Coaxial (HFC) uses both fiber optic and coaxial cables.',
                'subject_id': subject_id,
                'level': 1,
                'created_at': datetime.datetime.utcnow()
            }
        ]

        # Add questions if they don't exist
        for question in dcn_questions:
            if not questions.find_one({'text': question['text']}):
                questions.insert_one(question)

        # 3. Create default admin user if doesn't exist
        admin_user = users.find_one({'role': 'admin'})
        if not admin_user:
            admin = {
                'username': 'admin',
                'email': 'admin@quizora.com',
                'password_hash': generate_password_hash('admin123'),
                'role': 'admin'
            }
            users.insert_one(admin)

        # 4. Create default teacher if doesn't exist
        teacher_user = users.find_one({'role': 'teacher'})
        if not teacher_user:
            teacher = {
                'username': 'teacher',
                'email': 'teacher@quizora.com',
                'password_hash': generate_password_hash('teacher123'),
                'role': 'teacher'
            }
            users.insert_one(teacher)

        return '''
        Fixed everything! <br>
        1. Created/Verified Data Communication and Networks subject <br>
        2. Added all Level 1 questions <br>
        3. Created default admin user (if didn't exist) <br>
        4. Created default teacher user (if didn't exist) <br><br>
        
        Default Users:<br>
        Admin - Email: admin@quizora.com, Password: admin123<br>
        Teacher - Email: teacher@quizora.com, Password: teacher123<br><br>
        
        <a href="/login">Go to Login</a>
        '''

    except Exception as e:
        return f'Error occurred: {str(e)}'

# Add a new route to handle feedback submission
@app.route('/submit_quiz_feedback', methods=['POST'])
@login_required
def submit_quiz_feedback():
    data = request.form
    
    feedback = {
        'user_id': str(current_user.id),
        'subject_id': data.get('subject_id'),
        'level': int(data.get('level')),
        'rating': int(data.get('rating')),
        'difficulty': data.get('difficulty'),
        'comments': data.get('comments'),
        'date': datetime.datetime.utcnow()
    }
    
    # Store feedback in MongoDB
    db.quiz_feedback.insert_one(feedback)
    
    flash('Thank you for your feedback!', 'success')
    return redirect(url_for('subject_levels', subject_id=data.get('subject_id')))

if __name__ == '__main__':
    app.run(debug=True) 
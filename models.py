from datetime import datetime
from flask_login import UserMixin
from pymongo import MongoClient
from bson.objectid import ObjectId
import os
from dotenv import load_dotenv

load_dotenv()

# MongoDB connection
client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'))
db = client['quizora']

# Collections
users = db.users
subjects = db.subjects
questions = db.questions
practice_sessions = db.practice_sessions
achievements = db.achievements
challenges = db.challenges

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data.get('_id')) if user_data.get('_id') else None
        self.username = user_data.get('username')
        self.email = user_data.get('email')
        self.password_hash = user_data.get('password_hash')
        self.role = user_data.get('role', 'student')  # Default role is student
        self.current_streak = user_data.get('current_streak', 0)
        self.score = user_data.get('score', 0)
        self.created_at = user_data.get('created_at', datetime.utcnow())

    def is_admin(self):
        return self.role == 'admin'

    def is_teacher(self):
        return self.role == 'teacher'

    def is_student(self):
        return self.role == 'student'

    @staticmethod
    def get(user_id):
        user_data = users.find_one({'_id': ObjectId(user_id)})
        return User(user_data) if user_data else None

    @staticmethod
    def get_by_email(email):
        user_data = users.find_one({'email': email})
        return User(user_data) if user_data else None

    @staticmethod
    def get_by_username(username):
        user_data = users.find_one({'username': username})
        return User(user_data) if user_data else None

    def save(self):
        user_data = {
            'username': self.username,
            'email': self.email,
            'password_hash': self.password_hash,
            'role': self.role,
            'current_streak': self.current_streak,
            'score': self.score,
            'created_at': self.created_at
        }
        if not self.id:
            result = users.insert_one(user_data)
            self.id = str(result.inserted_id)
        else:
            users.update_one(
                {'_id': ObjectId(self.id)},
                {'$set': user_data}
            )

class Subject:
    def __init__(self, subject_data):
        self.id = str(subject_data.get('_id'))
        self.name = subject_data.get('name')
        self.description = subject_data.get('description')
        self.levels = subject_data.get('levels', [])

    @staticmethod
    def get_all():
        return [Subject(subject) for subject in subjects.find()]

    @staticmethod
    def get(subject_id):
        subject_data = subjects.find_one({'_id': ObjectId(subject_id)})
        return Subject(subject_data) if subject_data else None

    def save(self):
        subject_data = {
            'name': self.name,
            'description': self.description,
            'levels': self.levels
        }
        if not self.id:
            result = subjects.insert_one(subject_data)
            self.id = str(result.inserted_id)
        else:
            subjects.update_one(
                {'_id': ObjectId(self.id)},
                {'$set': subject_data}
            )

class Question:
    def __init__(self, question_data):
        self.id = str(question_data.get('_id'))
        self.subject_id = str(question_data.get('subject_id'))
        self.level = question_data.get('level')
        self.text = question_data.get('text')
        self.options = question_data.get('options', [])
        self.correct_answer = question_data.get('correct_answer')
        self.explanation = question_data.get('explanation')

    @staticmethod
    def get_by_subject_and_level(subject_id, level):
        # Convert subject_id to ObjectId if it's a string
        if isinstance(subject_id, str):
            subject_id = ObjectId(subject_id)
        return [Question(q) for q in questions.find({
            'subject_id': subject_id,
            'level': level
        })]

    @staticmethod
    def get_by_subject(subject_id):
        # Convert subject_id to ObjectId if it's a string
        if isinstance(subject_id, str):
            subject_id = ObjectId(subject_id)
        return [Question(q) for q in questions.find({
            'subject_id': subject_id
        })]

    @staticmethod
    def get(question_id):
        question_data = questions.find_one({'_id': ObjectId(question_id)})
        return Question(question_data) if question_data else None

    def save(self):
        question_data = {
            'subject_id': ObjectId(self.subject_id),
            'level': self.level,
            'text': self.text,
            'options': self.options,
            'correct_answer': self.correct_answer,
            'explanation': self.explanation
        }
        if not self.id:
            result = questions.insert_one(question_data)
            self.id = str(result.inserted_id)
        else:
            questions.update_one(
                {'_id': ObjectId(self.id)},
                {'$set': question_data}
            )

class PracticeSession:
    def __init__(self, session_data):
        self.id = str(session_data.get('_id'))
        self.user_id = str(session_data.get('user_id'))
        self.subject_id = str(session_data.get('subject_id'))
        self.level = session_data.get('level')
        self.score = session_data.get('score')
        self.total_questions = session_data.get('total_questions')
        self.date = session_data.get('date', datetime.utcnow())
        self.completed_questions = session_data.get('completed_questions', [])

    @staticmethod
    def get_user_sessions(user_id):
        return [PracticeSession(s) for s in practice_sessions.find({
            'user_id': ObjectId(user_id)
        }).sort('date', -1)]

    @staticmethod
    def get_completed_questions(user_id, subject_id=None):
        # Build the query
        query = {'user_id': ObjectId(user_id)}
        if subject_id:
            query['subject_id'] = ObjectId(subject_id)
        
        # Get all practice sessions for this user (and subject if specified)
        sessions = practice_sessions.find(query)
        
        # Extract completed questions from all sessions
        completed_questions = []
        for session in sessions:
            if 'completed_questions' in session:
                completed_questions.extend(session['completed_questions'])
        
        # Remove duplicates
        completed_questions = list(set(completed_questions))
        
        return completed_questions

    @staticmethod
    def get(session_id):
        session_data = practice_sessions.find_one({'_id': ObjectId(session_id)})
        return PracticeSession(session_data) if session_data else None

    def save(self):
        session_data = {
            'user_id': ObjectId(self.user_id),
            'subject_id': ObjectId(self.subject_id),
            'level': self.level,
            'score': self.score,
            'total_questions': self.total_questions,
            'date': self.date,
            'completed_questions': self.completed_questions
        }
        if not self.id:
            result = practice_sessions.insert_one(session_data)
            self.id = str(result.inserted_id)
        else:
            practice_sessions.update_one(
                {'_id': ObjectId(self.id)},
                {'$set': session_data}
            )

class Achievement:
    def __init__(self, achievement_data):
        self.id = str(achievement_data.get('_id'))
        self.user_id = str(achievement_data.get('user_id'))
        self.name = achievement_data.get('name')
        self.description = achievement_data.get('description')
        self.date_earned = achievement_data.get('date_earned', datetime.utcnow())

    @staticmethod
    def get_user_achievements(user_id):
        return [Achievement(a) for a in achievements.find({
            'user_id': ObjectId(user_id)
        }).sort('date_earned', -1)]

    @staticmethod
    def get(achievement_id):
        achievement_data = achievements.find_one({'_id': ObjectId(achievement_id)})
        return Achievement(achievement_data) if achievement_data else None

    def save(self):
        achievement_data = {
            'user_id': ObjectId(self.user_id),
            'name': self.name,
            'description': self.description,
            'date_earned': self.date_earned
        }
        if not self.id:
            result = achievements.insert_one(achievement_data)
            self.id = str(result.inserted_id)
        else:
            achievements.update_one(
                {'_id': ObjectId(self.id)},
                {'$set': achievement_data}
            )

class Challenge:
    def __init__(self, challenge_data):
        self.id = str(challenge_data.get('_id'))
        self.sender_id = str(challenge_data.get('sender_id'))
        self.receiver_id = str(challenge_data.get('receiver_id'))
        self.subject_id = str(challenge_data.get('subject_id'))
        self.status = challenge_data.get('status', 'pending')
        self.date_sent = challenge_data.get('date_sent', datetime.utcnow())
        self.sender_score = challenge_data.get('sender_score')
        self.receiver_score = challenge_data.get('receiver_score')
        self.winner_id = str(challenge_data.get('winner_id')) if challenge_data.get('winner_id') else None
        
        # Get related objects
        self.sender = User.get(self.sender_id) if self.sender_id else None
        self.receiver = User.get(self.receiver_id) if self.receiver_id else None
        self.subject = Subject.get(self.subject_id) if self.subject_id else None

    @staticmethod
    def get_user_challenges(user_id):
        return [Challenge(c) for c in challenges.find({
            '$or': [
                {'sender_id': ObjectId(user_id)},
                {'receiver_id': ObjectId(user_id)}
            ]
        }).sort('date_sent', -1)]

    @staticmethod
    def get_received_challenges(user_id):
        return [Challenge(c) for c in challenges.find({
            'receiver_id': ObjectId(user_id)
        }).sort('date_sent', -1)]

    @staticmethod
    def get_sent_challenges(user_id):
        return [Challenge(c) for c in challenges.find({
            'sender_id': ObjectId(user_id)
        }).sort('date_sent', -1)]

    @staticmethod
    def get(challenge_id):
        challenge_data = challenges.find_one({'_id': ObjectId(challenge_id)})
        return Challenge(challenge_data) if challenge_data else None

    def save(self):
        challenge_data = {
            'sender_id': ObjectId(self.sender_id),
            'receiver_id': ObjectId(self.receiver_id),
            'subject_id': ObjectId(self.subject_id),
            'status': self.status,
            'date_sent': self.date_sent,
            'sender_score': self.sender_score,
            'receiver_score': self.receiver_score,
            'winner_id': ObjectId(self.winner_id) if self.winner_id else None
        }
        if not self.id:
            result = challenges.insert_one(challenge_data)
            self.id = str(result.inserted_id)
        else:
            challenges.update_one(
                {'_id': ObjectId(self.id)},
                {'$set': challenge_data}
            ) 
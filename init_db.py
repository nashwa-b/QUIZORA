from pymongo import MongoClient
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

# Connect to MongoDB
client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'))
db = client['quizora']

# Create collections if they don't exist
collections = ['users', 'subjects', 'questions', 'practice_sessions', 'achievements', 'challenges']
for collection in collections:
    if collection not in db.list_collection_names():
        db.create_collection(collection)

# Initialize subjects if they don't exist
if db.subjects.count_documents({}) == 0:
    subjects = [
        {
            'name': 'Operating Systems',
            'description': 'Learn about the core concepts of operating systems, including process management, memory management, and file systems.',
            'levels': [1, 2, 3, 4, 5]
        },
        {
            'name': 'Database Management Systems',
            'description': 'Master the fundamentals of DBMS, including data modeling, SQL, and database design.',
            'levels': [1, 2, 3, 4, 5]
        },
        {
            'name': 'Data Communication & Networking',
            'description': 'Understand the principles of data communication, network protocols, and network security.',
            'levels': [1, 2, 3, 4, 5]
        }
    ]
    db.subjects.insert_many(subjects)

# Initialize sample questions if they don't exist
if db.questions.count_documents({}) == 0:
    questions = [
        {
            'subject_id': db.subjects.find_one({'name': 'Operating Systems'})['_id'],
            'level': 1,
            'text': 'What is the primary function of an operating system?',
            'options': [
                'Manage hardware resources',
                'Play games',
                'Browse the internet',
                'Create documents'
            ],
            'correct_answer': 1,
            'explanation': 'The primary function of an operating system is to manage hardware resources and provide a user interface for interacting with the computer.'
        },
        {
            'subject_id': db.subjects.find_one({'name': 'Database Management Systems'})['_id'],
            'level': 1,
            'text': 'What is a primary key in a database?',
            'options': [
                'A unique identifier for each record',
                'The first column in a table',
                'A backup of the database',
                'The password to access the database'
            ],
            'correct_answer': 1,
            'explanation': 'A primary key is a column or set of columns that uniquely identifies each record in a table.'
        },
        {
            'subject_id': db.subjects.find_one({'name': 'Data Communication & Networking'})['_id'],
            'level': 1,
            'text': 'What is the purpose of the OSI model?',
            'options': [
                'To standardize network communication',
                'To create faster networks',
                'To make networks more secure',
                'To reduce network costs'
            ],
            'correct_answer': 1,
            'explanation': 'The OSI (Open Systems Interconnection) model provides a standardized framework for understanding how different network protocols interact.'
        }
    ]
    db.questions.insert_many(questions)

print("Database initialized successfully!") 
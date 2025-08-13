from werkzeug.security import generate_password_hash
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

# MongoDB connection
client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'))
db = client['quizora']
users = db.users

def create_test_users():
    # First, remove any existing users
    users.delete_many({})
    
    # Create test users
    test_users = [
        {
            'username': 'admin',
            'email': 'admin@quizora.com',
            'password_hash': generate_password_hash('admin123'),
            'role': 'admin',
            'current_streak': 0,
            'score': 0
        },
        {
            'username': 'teacher',
            'email': 'teacher@quizora.com',
            'password_hash': generate_password_hash('teacher123'),
            'role': 'teacher',
            'current_streak': 0,
            'score': 0
        },
        {
            'username': 'student',
            'email': 'student@quizora.com',
            'password_hash': generate_password_hash('student123'),
            'role': 'student',
            'current_streak': 0,
            'score': 0
        }
    ]
    
    # Insert users
    for user_data in test_users:
        result = users.insert_one(user_data)
        print(f"Created {user_data['role']} user: {user_data['username']}")
        print(f"Email: {user_data['email']}")
        if user_data['role'] == 'student':
            print("Password: student123")
        elif user_data['role'] == 'teacher':
            print("Password: teacher123")
        else:
            print("Password: admin123")
        print("-" * 50)

if __name__ == '__main__':
    print("Creating test users...")
    create_test_users()
    print("\nTest users created successfully!") 
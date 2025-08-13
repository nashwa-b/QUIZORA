from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

# Connect to MongoDB
client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'))
db = client['quizora']

# Get DCN subject
dcn_subject = db.subjects.find_one({'name': 'Data Communication & Networking'})
if not dcn_subject:
    print("DCN subject not found!")
    exit(1)

# Get all questions for DCN level 1
questions = list(db.questions.find({
    'subject_id': dcn_subject['_id'],
    'level': 1
}))

print(f"Found {len(questions)} questions for DCN Level 1:")
for q in questions:
    print(f"\nQuestion: {q['question_text']}")
    print(f"Options: {q['options']}")
    print(f"Correct Answer: {q['correct_answer']}")
    print("-" * 50) 
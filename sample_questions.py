import json

SAMPLE_QUESTIONS = [
    {
        "subject": "Operating Systems",
        "level": 1,
        "question": "What is the primary function of an operating system?",
        "options": json.dumps([
            "Manage hardware resources",
            "Play games",
            "Browse the internet",
            "Create documents"
        ]),
        "correct_answer": "Manage hardware resources",
        "explanation": "The primary function of an operating system is to manage hardware resources and provide a user interface for interacting with the computer.",
        "hint": "Think about what the OS does between the user and the hardware."
    },
    {
        "subject": "DBMS",
        "level": 1,
        "question": "What is a primary key in a database?",
        "options": json.dumps([
            "A unique identifier for each record",
            "The first column in a table",
            "A backup of the database",
            "The password to access the database"
        ]),
        "correct_answer": "A unique identifier for each record",
        "explanation": "A primary key is a column or set of columns that uniquely identifies each record in a table.",
        "hint": "Think about what makes each record unique in a table."
    },
    {
        "subject": "Data Communication & Networking",
        "level": 1,
        "question": "What is the purpose of the OSI model?",
        "options": json.dumps([
            "To standardize network communication",
            "To create faster networks",
            "To make networks more secure",
            "To reduce network costs"
        ]),
        "correct_answer": "To standardize network communication",
        "explanation": "The OSI (Open Systems Interconnection) model provides a standardized framework for understanding how different network protocols interact.",
        "hint": "Think about what 'OSI' stands for and its main purpose."
    },
    {
        "subject": "Data Structures",
        "level": 1,
        "question": "What is the time complexity of binary search?",
        "options": json.dumps([
            "O(log n)",
            "O(n)",
            "O(n²)",
            "O(1)"
        ]),
        "correct_answer": "O(log n)",
        "explanation": "Binary search has a time complexity of O(log n) because it divides the search space in half with each comparison.",
        "hint": "Think about how the search space is reduced in each step."
    }
]

def insert_sample_questions(cursor):
    for question in SAMPLE_QUESTIONS:
        cursor.execute('''
            INSERT INTO questions 
            (subject, level, question, options, correct_answer, explanation, hint)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            question["subject"],
            question["level"],
            question["question"],
            question["options"],
            question["correct_answer"],
            question["explanation"],
            question["hint"]
        )) 
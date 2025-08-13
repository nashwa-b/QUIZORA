import json
import random
import sqlite3

class QuizManager:
    def __init__(self, db_connection):
        self.conn = db_connection
        self.cursor = db_connection.cursor()
        
    def get_questions(self, subject, level):
        self.cursor.execute('''
            SELECT * FROM questions 
            WHERE subject = ? AND level = ?
            ORDER BY RANDOM() LIMIT 5
        ''', (subject, level))
        return self.cursor.fetchall()
        
    def check_answer(self, question_id, user_answer):
        self.cursor.execute('''
            SELECT correct_answer, explanation FROM questions 
            WHERE id = ?
        ''', (question_id,))
        result = self.cursor.fetchone()
        if result:
            correct_answer, explanation = result
            is_correct = user_answer.lower() == correct_answer.lower()
            return {
                'is_correct': is_correct,
                'explanation': explanation
            }
        return None
        
    def get_hint(self, question_id):
        self.cursor.execute('''
            SELECT hint FROM questions 
            WHERE id = ?
        ''', (question_id,))
        result = self.cursor.fetchone()
        return result[0] if result else None
        
    def update_user_progress(self, username, new_level, score_increment):
        self.cursor.execute('''
            UPDATE users 
            SET level = ?, score = score + ? 
            WHERE username = ?
        ''', (new_level, score_increment, username))
        self.conn.commit()
        
    def get_user_level(self, username):
        self.cursor.execute('''
            SELECT level FROM users 
            WHERE username = ?
        ''', (username,))
        result = self.cursor.fetchone()
        return result[0] if result else 1

class QuizSession:
    def __init__(self, quiz_manager, username, subject):
        self.quiz_manager = quiz_manager
        self.username = username
        self.subject = subject
        self.current_level = quiz_manager.get_user_level(username)
        self.questions = []
        self.current_question_index = 0
        self.score = 0
        self.load_questions()
        
    def load_questions(self):
        self.questions = self.quiz_manager.get_questions(
            self.subject,
            self.current_level
        )
        
    def get_current_question(self):
        if self.current_question_index < len(self.questions):
            return self.questions[self.current_question_index]
        return None
        
    def submit_answer(self, answer):
        current_question = self.get_current_question()
        if current_question:
            result = self.quiz_manager.check_answer(
                current_question[0],  # question_id
                answer
            )
            if result and result['is_correct']:
                self.score += 1
            return result
        return None
        
    def get_hint(self):
        current_question = self.get_current_question()
        if current_question:
            return self.quiz_manager.get_hint(current_question[0])
        return None
        
    def next_question(self):
        self.current_question_index += 1
        if self.current_question_index >= len(self.questions):
            # Update user progress
            new_level = self.current_level
            if self.score >= 4:  # If user got 4 or more questions correct
                new_level = min(self.current_level + 1, 5)  # Max level is 5
            self.quiz_manager.update_user_progress(
                self.username,
                new_level,
                self.score
            )
            return False
        return True
        
    def get_progress(self):
        return {
            'current': self.current_question_index + 1,
            'total': len(self.questions),
            'score': self.score,
            'level': self.current_level
        } 
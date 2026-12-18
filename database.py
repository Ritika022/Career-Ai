import json
import sqlite3
from pathlib import Path

DB_NAME = Path(__file__).with_name("careerai.db")


def create_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            education TEXT,
            skills TEXT,
            interests TEXT,
            career_goal TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interview_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            career_role TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            status TEXT DEFAULT 'generated',
            score INTEGER,
            correct_count INTEGER DEFAULT 0,
            wrong_count INTEGER DEFAULT 0,
            unanswered_count INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interview_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            attempt_id INTEGER NOT NULL,
            question_number INTEGER NOT NULL,
            topic TEXT,
            question_text TEXT NOT NULL,
            model_answer TEXT NOT NULL,
            evaluation_points TEXT,
            student_answer TEXT DEFAULT '',
            is_correct INTEGER,
            feedback TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_student(name, education, skills, interests, career_goal):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students
        (name, education, skills, interests, career_goal)
        VALUES (?, ?, ?, ?, ?)
    """, (name, education, skills, interests, career_goal))

    conn.commit()
    conn.close()


def get_students():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students ORDER BY id DESC")
    students = cursor.fetchall()

    conn.close()
    return students


def get_student(student_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    )

    student = cursor.fetchone()
    conn.close()
    return student


def update_student(student_id, name, education, skills, interests, career_goal):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE students
        SET name = ?, education = ?, skills = ?,
            interests = ?, career_goal = ?
        WHERE id = ?
    """, (name, education, skills, interests, career_goal, student_id))

    conn.commit()
    conn.close()


def delete_student(student_id):
    conn = sqlite3.connect(DB_NAME)

    try:
        cursor = conn.cursor()

        # Delete the student's interview questions
        cursor.execute("""
            DELETE FROM interview_questions
            WHERE attempt_id IN (
                SELECT id FROM interview_attempts
                WHERE student_id = ?
            )
        """, (student_id,))

        # Delete the student's interview attempts
        cursor.execute("""
            DELETE FROM interview_attempts
            WHERE student_id = ?
        """, (student_id,))

        # Delete the actual student profile
        cursor.execute("""
            DELETE FROM students
            WHERE id = ?
        """, (student_id,))

        deleted = cursor.rowcount

        conn.commit()
        return deleted > 0

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

def get_interview_question_history(student_id, career_role, difficulty):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT q.question_text
        FROM interview_questions q
        JOIN interview_attempts a ON q.attempt_id = a.id
        WHERE a.student_id = ?
          AND a.career_role = ?
          AND a.difficulty = ?
        ORDER BY a.id DESC, q.question_number ASC
    """, (student_id, career_role, difficulty))

    questions = [row[0] for row in cursor.fetchall()]

    conn.close()
    return questions


def save_interview_attempt(student_id, career_role, difficulty, questions):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO interview_attempts
        (student_id, career_role, difficulty, status)
        VALUES (?, ?, ?, 'generated')
    """, (student_id, career_role, difficulty))

    attempt_id = cursor.lastrowid

    for number, question in enumerate(questions, start=1):

        cursor.execute("""
            INSERT INTO interview_questions
            (attempt_id, question_number, topic, question_text,
             model_answer, evaluation_points)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            attempt_id,
            number,
            question["topic"],
            question["question"],
            question["model_answer"],
            json.dumps(question["key_points"])
        ))

    conn.commit()
    conn.close()

    return attempt_id

def get_interview_attempt(attempt_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT student_id, career_role, difficulty, status
        FROM interview_attempts
        WHERE id = ?
    """, (attempt_id,))

    attempt = cursor.fetchone()
    conn.close()

    return attempt


def get_interview_questions(attempt_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, question_number, topic, question_text
        FROM interview_questions
        WHERE attempt_id = ?
        ORDER BY question_number
    """, (attempt_id,))

    questions = cursor.fetchall()
    conn.close()

    return questions


def save_interview_answers(attempt_id, answers):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    for question_id, answer in answers.items():

        cursor.execute("""
            UPDATE interview_questions
            SET student_answer = ?
            WHERE id = ? AND attempt_id = ?
        """, (answer, question_id, attempt_id))

    cursor.execute("""
        UPDATE interview_attempts
        SET status = 'submitted'
        WHERE id = ?
    """, (attempt_id,))

    conn.commit()
    conn.close()

def get_interview_evaluation_data(attempt_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, question_number, topic, question_text,
               model_answer, evaluation_points, student_answer
        FROM interview_questions
        WHERE attempt_id = ?
        ORDER BY question_number
    """, (attempt_id,))

    rows = cursor.fetchall()
    conn.close()

    return rows


def save_interview_results(attempt_id, evaluations):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    evaluation_map = {
        int(item["question_number"]): item
        for item in evaluations
    }

    cursor.execute("""
        SELECT question_number, student_answer
        FROM interview_questions
        WHERE attempt_id = ?
    """, (attempt_id,))

    questions = cursor.fetchall()

    if len(questions) != 20:
        conn.close()
        raise ValueError("Interview must contain exactly 20 questions.")

    for number, answer in questions:

        answer = (answer or "").strip()

        if not answer:
            is_correct = None
            feedback = "Not answered. No marks awarded."

        else:
            result = evaluation_map.get(number)

            if result is None:
                conn.close()
                raise ValueError(
                    f"Evaluation missing for question {number}."
                )

            is_correct = 1 if result["is_correct"] else 0
            feedback = result["feedback"]

        cursor.execute("""
            UPDATE interview_questions
            SET is_correct = ?, feedback = ?
            WHERE attempt_id = ? AND question_number = ?
        """, (is_correct, feedback, attempt_id, number))

    cursor.execute("""
        SELECT
            SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END),
            SUM(CASE WHEN is_correct = 0
                      AND TRIM(student_answer) != ''
                     THEN 1 ELSE 0 END),
            SUM(CASE WHEN TRIM(student_answer) = ''
                     THEN 1 ELSE 0 END)
        FROM interview_questions
        WHERE attempt_id = ?
    """, (attempt_id,))

    counts = cursor.fetchone()

    correct = counts[0] or 0
    wrong = counts[1] or 0
    unanswered = counts[2] or 0

    cursor.execute("""
        UPDATE interview_attempts
        SET status = 'evaluated',
            score = ?,
            correct_count = ?,
            wrong_count = ?,
            unanswered_count = ?
        WHERE id = ?
    """, (correct, correct, wrong, unanswered, attempt_id))

    conn.commit()
    conn.close()

    return {
        "score": correct,
        "correct": correct,
        "wrong": wrong,
        "unanswered": unanswered
    }


def get_interview_attempt_result(attempt_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, student_id, career_role, difficulty,
               status, score, correct_count, wrong_count,
               unanswered_count, created_at
        FROM interview_attempts
        WHERE id = ?
    """, (attempt_id,))

    result = cursor.fetchone()
    conn.close()

    return result


def get_interview_results(attempt_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, question_number, topic, question_text,
               model_answer, student_answer, is_correct, feedback
        FROM interview_questions
        WHERE attempt_id = ?
        ORDER BY CAST(question_number AS INTEGER) ASC, id ASC
    """, (attempt_id,))

    results = cursor.fetchall()
    conn.close()

    return results

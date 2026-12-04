
import sqlite3
from pathlib import Path

# Database file location
DB_PATH = Path(__file__).parent / "learnova.db"


def get_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    """Create all required database tables."""

    conn = get_connection()
    cursor = conn.cursor()

    # Students Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            age INTEGER,
            course TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Quiz Results Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT NOT NULL,
            total_questions INTEGER DEFAULT 0,
            correct_answers INTEGER DEFAULT 0,
            score REAL DEFAULT 0,
            quiz_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)

    # Study Plans Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT NOT NULL,
            task TEXT NOT NULL,
            study_date TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)

    conn.commit()
    conn.close()


def add_student(name, email, age=None, course=None):
    """Add a new student to the database."""

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO students (name, email, age, course)
            VALUES (?, ?, ?, ?)
        """, (name, email, age, course))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def get_students():
    """Get all registered students."""

    conn = get_connection()
    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    conn.close()
    return students


def add_study_plan(student_id, subject, task, study_date):
    """Add a study plan."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO study_plans
        (student_id, subject, task, study_date)
        VALUES (?, ?, ?, ?)
    """, (student_id, subject, task, study_date))

    conn.commit()
    conn.close()


def get_study_plans(student_id):
    """Get study plans for a student."""

    conn = get_connection()

    plans = conn.execute("""
        SELECT * FROM study_plans
        WHERE student_id = ?
        ORDER BY study_date
    """, (student_id,)).fetchall()

    conn.close()
    return plans


def add_quiz_result(student_id, subject, total_questions,
                    correct_answers, score):
    """Save quiz result."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO quiz_results
        (student_id, subject, total_questions, correct_answers, score)
        VALUES (?, ?, ?, ?, ?)
    """, (
        student_id,
        subject,
        total_questions,
        correct_answers,
        score
    ))

    conn.commit()
    conn.close()


def get_quiz_results(student_id):
    """Get quiz results for a student."""

    conn = get_connection()

    results = conn.execute("""
        SELECT * FROM quiz_results
        WHERE student_id = ?
        ORDER BY quiz_date DESC
    """, (student_id,)).fetchall()

    conn.close()
    return results

import hashlib
import secrets
import hmac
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
            password_hash TEXT NOT NULL,
            age INTEGER,
            course TEXT,
            mobile_number TEXT,
            class_year TEXT,
            stream TEXT,
            institution TEXT,
            roll_number TEXT,
            date_of_birth TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("PRAGMA table_info(students)")
    columns = [row["name"] for row in cursor.fetchall()]

    new_columns = [
        ("password_hash", "TEXT NOT NULL DEFAULT ''"),
        ("mobile_number", "TEXT"),
        ("class_year", "TEXT"),
        ("stream", "TEXT"),
        ("institution", "TEXT"),
        ("roll_number", "TEXT"),
        ("date_of_birth", "TEXT")
    ]

    for column, definition in new_columns:
        if column not in columns:
            cursor.execute(
                f"ALTER TABLE students ADD COLUMN {column} {definition}"
            )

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
    # Quiz Attempts Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_attempts (
            attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            score REAL DEFAULT 0,
            total_questions INTEGER DEFAULT 0,
            percentage REAL DEFAULT 0,
            attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)

    # Quiz Responses Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_responses (
            response_id INTEGER PRIMARY KEY AUTOINCREMENT,
            attempt_id INTEGER NOT NULL,
            question_id INTEGER,
            selected_answer TEXT,
            is_correct INTEGER DEFAULT 0,
            FOREIGN KEY (attempt_id) REFERENCES quiz_attempts(attempt_id)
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
def hash_password(password):
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()

    return salt + "$" + password_hash


def verify_password(password, stored_hash):
    try:
        salt, original_hash = stored_hash.split("$")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            100000
        ).hex()

        return hmac.compare_digest(new_hash, original_hash)

    except (ValueError, AttributeError):
        return False


def register_student(name, email, password, age=None, course=None):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO students
            (name, email, password_hash, age, course)
            VALUES (?, ?, ?, ?, ?)
        """, (
            name,
            email.lower().strip(),
            hash_password(password),
            age,
            course
        ))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def authenticate_student(email, password):
    conn = get_connection()

    try:
        student = conn.execute("""
            SELECT * FROM students
            WHERE email = ?
        """, (email.lower().strip(),)).fetchone()

        if student and verify_password(
            password,
            student["password_hash"]
        ):
            return student

        return None

    finally:
        conn.close()

def check_password_data():
    conn = get_connection()

    rows = conn.execute("""
        SELECT email, password_hash
        FROM students
    """).fetchall()

    for row in rows:
        print(
            row["email"],
            "HASH EXISTS:", bool(row["password_hash"]),
            "FORMAT OK:",
            bool(row["password_hash"]) and "$" in row["password_hash"]
        )

    conn.close()


def save_quiz_attempt(student_id, topic, score, total_questions):
    conn = get_connection()

    try:
        percentage = (
            (score / total_questions) * 100
            if total_questions > 0 else 0
        )

        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO quiz_attempts
            (student_id, topic, score, total_questions, percentage)
            VALUES (?, ?, ?, ?, ?)
        """, (
            student_id,
            topic,
            score,
            total_questions,
            percentage
        ))

        conn.commit()
        return cursor.lastrowid

    finally:
        conn.close()
    try:
        percentage = (
            (score / total_questions) * 100
            if total_questions > 0 else 0
        )

        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO quiz_attempts
            (student_id, topic, score, total_questions, percentage)
            VALUES (?, ?, ?, ?, ?)
        """, (
            student_id,
            topic,
            score,
            total_questions,
            percentage
        ))

        conn.commit()
        return cursor.lastrowid

    finally:
        conn.close()

def get_quiz_attempts(student_id):
    conn = get_connection()

    try:
        return conn.execute("""
            SELECT * FROM quiz_attempts
            WHERE student_id = ?
            ORDER BY attempted_at DESC
        """, (student_id,)).fetchall()

    finally:
        conn.close()

def save_quiz_response(attempt_id, question_id, selected_answer, is_correct):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO quiz_responses
            (attempt_id, question_id, selected_answer, is_correct)
            VALUES (?, ?, ?, ?)
        """, (
            attempt_id,
            question_id,
            selected_answer,
            int(is_correct)
        ))

        conn.commit()

    finally:
        conn.close()

def get_quiz_responses(attempt_id):
    conn = get_connection()

    try:
        return conn.execute("""
            SELECT * FROM quiz_responses
            WHERE attempt_id = ?
        """, (attempt_id,)).fetchall()

    finally:
        conn.close()
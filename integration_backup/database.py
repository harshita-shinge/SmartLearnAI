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
def get_student_by_email(email):
    conn = get_connection()

    student = conn.execute("""
        SELECT
            id,
            name,
            email,
            age,
            course,
            mobile_number,
            class_year,
            stream,
            institution,
            roll_number,
            date_of_birth
        FROM students
        WHERE email = ?
    """, (email,)).fetchone()

    conn.close()
    return student
def update_student_profile(student_id, data):
    """Update student personal profile."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE students
        SET
            name = ?,
            age = ?,
            course = ?,
            mobile_number = ?,
            class_year = ?,
            stream = ?,
            institution = ?,
            roll_number = ?,
            date_of_birth = ?
        WHERE id = ?
    """, (
        data.get("name"),
        data.get("age"),
        data.get("course"),
        data.get("mobile_number"),
        data.get("class_year"),
        data.get("stream"),
        data.get("institution"),
        data.get("roll_number"),
        data.get("date_of_birth"),
        student_id
    ))

    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()

    return updated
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

def save_study_plan(student_id, subject, task, study_date):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO study_plans
            (student_id, subject, task, study_date)
            VALUES (?, ?, ?, ?)
        """, (student_id, subject, task, study_date))

        conn.commit()
        return True

    except Exception as e:
        print("Study plan save error:", e)
        return False

    finally:
        conn.close()

def update_study_plan(plan_id, subject, task, study_date):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE study_plans
            SET subject = ?, task = ?, study_date = ?
            WHERE id = ?
        """, (subject, task, study_date, plan_id))

        conn.commit()
        return cursor.rowcount > 0

    except Exception as e:
        print("Study plan update error:", e)
        return False

    finally:
        conn.close()
def update_study_plan_status(plan_id, status):
    conn = get_connection()

    try:
        conn.execute("""
            UPDATE study_plans
            SET status = ?
            WHERE id = ?
        """, (status, plan_id))

        conn.commit()
        return True

    except Exception as e:
        print("Study plan status update error:", e)
        return False

    finally:
        conn.close()
def delete_study_plan(plan_id):

    conn = get_connection()

    try:
        conn.execute("""
            DELETE FROM study_plans
            WHERE id = ?
        """, (plan_id,))

        conn.commit()
        return True

    except Exception as e:
        print("Study plan delete error:", e)
        return False

    finally:
        conn.close()
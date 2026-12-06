"""
SQLite data-access layer for Learnova AI.

Improvements over the original:
  - A single `_connection()` context manager replaces the repeated
    open/commit/finally-close boilerplate (DRY, no leaked connections).
  - The unreachable duplicated block inside save_quiz_attempt is gone.
  - Password hashing is delegated to passwords.py (SRP).
  - Functions are grouped per table for readability.

The public function names and signatures are unchanged, so all existing
callers (app.py, modules/attempt_tracker.py) continue to work.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from smart_learning_app.passwords import hash_password, verify_password

# Database file location
DB_PATH = Path(__file__).parent / "learnova.db"


# --- Connection management -----------------------------------------------------

@contextmanager
def _connection():
    """Yield a connection that auto-commits on success and always closes."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_connection():
    """Create and return a database connection (kept for backward compat)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# --- Schema ---------------------------------------------------------------------

SCHEMA_STATEMENTS = (
    """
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
    """,
    """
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
    """,
    """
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
    """,
    """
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
    """,
    """
    CREATE TABLE IF NOT EXISTS quiz_responses (
        response_id INTEGER PRIMARY KEY AUTOINCREMENT,
        attempt_id INTEGER NOT NULL,
        question_id INTEGER,
        selected_answer TEXT,
        is_correct INTEGER DEFAULT 0,
        FOREIGN KEY (attempt_id) REFERENCES quiz_attempts(attempt_id)
    )
    """,
)

STUDENTS_MIGRATIONS = (
    ("password_hash", "TEXT NOT NULL DEFAULT ''"),
    ("mobile_number", "TEXT"),
    ("class_year", "TEXT"),
    ("stream", "TEXT"),
    ("institution", "TEXT"),
    ("roll_number", "TEXT"),
    ("date_of_birth", "TEXT"),
)


def create_tables():
    """Create all required database tables and run light migrations."""
    with _connection() as conn:
        cursor = conn.cursor()

        for statement in SCHEMA_STATEMENTS:
            cursor.execute(statement)

        # Light-weight column migration for the students table
        cursor.execute("PRAGMA table_info(students)")
        existing_columns = {row["name"] for row in cursor.fetchall()}

        for column, definition in STUDENTS_MIGRATIONS:
            if column not in existing_columns:
                cursor.execute(
                    f"ALTER TABLE students ADD COLUMN {column} {definition}"
                )


# --- Students --------------------------------------------------------------------

def register_student(name, email, password, age=None, course=None):
    """Create a student account with a hashed password."""
    try:
        with _connection() as conn:
            conn.execute(
                """
                INSERT INTO students
                (name, email, password_hash, age, course)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, email.lower().strip(), hash_password(password), age, course),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def authenticate_student(email, password):
    """Return the student row if credentials match, else None."""
    with _connection() as conn:
        student = conn.execute(
            "SELECT * FROM students WHERE email = ?",
            (email.lower().strip(),),
        ).fetchone()

    if student and verify_password(password, student["password_hash"]):
        return student
    return None


def add_student(name, email, age=None, course=None):
    """Add a new student (legacy helper kept for compatibility)."""
    try:
        with _connection() as conn:
            conn.execute(
                "INSERT INTO students (name, email, age, course) VALUES (?, ?, ?, ?)",
                (name, email, age, course),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def get_students():
    """Get all registered students."""
    with _connection() as conn:
        return conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()


<<<<<<< HEAD
def update_student_profile(
    student_id,
    name,
    age,
    course,
    mobile,
    class_year,
    stream,
    institution,
    roll_number,
    date_of_birth,
):
    """Update a student's profile fields; return the fresh row or None."""
    with _connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE students SET
                name = ?, age = ?, course = ?, mobile_number = ?,
                class_year = ?, stream = ?, institution = ?,
                roll_number = ?, date_of_birth = ?
            WHERE id = ?
            """,
            (
                name, age, course, mobile,
                class_year, stream, institution,
                roll_number, date_of_birth, student_id,
            ),
        )

        if cursor.rowcount == 0:
            return None

        return cursor.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()


# --- Study plans -------------------------------------------------------------------
=======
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
>>>>>>> e82592d (Uploading changes)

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
    with _connection() as conn:
        conn.execute(
            """
            INSERT INTO study_plans (student_id, subject, task, study_date)
            VALUES (?, ?, ?, ?)
            """,
            (student_id, subject, task, study_date),
        )


def get_study_plans(student_id):
    """Get study plans for a student."""
    with _connection() as conn:
        return conn.execute(
            """
            SELECT * FROM study_plans
            WHERE student_id = ?
            ORDER BY study_date
            """,
            (student_id,),
        ).fetchall()

<<<<<<< HEAD

# --- Quiz results -------------------------------------------------------------------

def add_quiz_result(student_id, subject, total_questions, correct_answers, score):
    """Save quiz result."""
    with _connection() as conn:
        conn.execute(
            """
            INSERT INTO quiz_results
            (student_id, subject, total_questions, correct_answers, score)
            VALUES (?, ?, ?, ?, ?)
            """,
            (student_id, subject, total_questions, correct_answers, score),
        )


def get_quiz_results(student_id):
    """Get quiz results for a student."""
    with _connection() as conn:
        return conn.execute(
            """
            SELECT * FROM quiz_results
            WHERE student_id = ?
            ORDER BY quiz_date DESC
            """,
            (student_id,),
        ).fetchall()


# --- Quiz attempts -------------------------------------------------------------------

def save_quiz_attempt(student_id, topic, score, total_questions):
    """Persist a quiz attempt and return its new id."""
    percentage = (score / total_questions) * 100 if total_questions > 0 else 0

    with _connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO quiz_attempts
            (student_id, topic, score, total_questions, percentage)
            VALUES (?, ?, ?, ?, ?)
            """,
            (student_id, topic, score, total_questions, percentage),
        )
        return cursor.lastrowid


def get_quiz_attempts(student_id):
    """Return attempts for a student, newest first."""
    with _connection() as conn:
        return conn.execute(
            """
            SELECT * FROM quiz_attempts
            WHERE student_id = ?
            ORDER BY attempted_at DESC
            """,
            (student_id,),
        ).fetchall()


# --- Quiz responses --------------------------------------------------------------------

def save_quiz_response(attempt_id, question_id, selected_answer, is_correct):
    """Persist one per-question response for an attempt."""
    with _connection() as conn:
        conn.execute(
            """
            INSERT INTO quiz_responses
            (attempt_id, question_id, selected_answer, is_correct)
            VALUES (?, ?, ?, ?)
            """,
            (attempt_id, question_id, selected_answer, int(is_correct)),
        )


def get_quiz_responses(attempt_id):
    """Return all per-question responses for an attempt."""
    with _connection() as conn:
        return conn.execute(
            "SELECT * FROM quiz_responses WHERE attempt_id = ?",
            (attempt_id,),
        ).fetchall()


# --- Diagnostics -------------------------------------------------------------------------

def check_password_data():
    """Debug helper: report password-hash health for every student row."""
    with _connection() as conn:
        rows = conn.execute(
            "SELECT email, password_hash FROM students"
        ).fetchall()

    for row in rows:
        print(
            row["email"],
            "HASH EXISTS:", bool(row["password_hash"]),
            "FORMAT OK:",
            bool(row["password_hash"]) and "$" in row["password_hash"],
        )
=======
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
>>>>>>> e82592d (Uploading changes)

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
    CREATE TABLE IF NOT EXISTS study_gardens (
        student_id INTEGER PRIMARY KEY,
        xp INTEGER DEFAULT 0,
        total_tasks_completed INTEGER DEFAULT 0,
        FOREIGN KEY (student_id) REFERENCES students(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS study_streaks (
    student_id INTEGER PRIMARY KEY,
    current_streak INTEGER DEFAULT 0,
    longest_streak INTEGER DEFAULT 0,
    last_active_date TEXT,
    FOREIGN KEY (student_id) REFERENCES students(id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS daily_quest_claims (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        quest_date TEXT NOT NULL,
        reward_xp INTEGER DEFAULT 20,
        UNIQUE(student_id, quest_date),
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
STUDY_PLANS_MIGRATIONS = (
    ("completed_at", "TIMESTAMP"),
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
        # Migration for study plans
        cursor.execute("PRAGMA table_info(study_plans)")
        existing_plan_columns = {
            row["name"] for row in cursor.fetchall()
        }

        for column, definition in STUDY_PLANS_MIGRATIONS:
            if column not in existing_plan_columns:
                cursor.execute(
                    f"ALTER TABLE study_plans ADD COLUMN {column} {definition}"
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



def get_student_by_email(email):
    """Get a student by email address."""
    with _connection() as conn:
        return conn.execute(
            """
            SELECT *
            FROM students
            WHERE email = ?
            """,
            (email,),
        ).fetchone()


def update_student_profile(
    student_id,
    name=None,
    age=None,
    course=None,
    mobile=None,
    class_year=None,
    stream=None,
    institution=None,
    roll_number=None,
    date_of_birth=None,
):
    """Update a student's profile using either supported calling style.

    Supports:
    1. update_student_profile(student_id, data_dict)
    2. update_student_profile(student_id, name, age, course, ...)
    """
    if isinstance(name, dict):
        data = name
        name = data.get("name")
        age = data.get("age")
        course = data.get("course")
        mobile = data.get("mobile_number")
        class_year = data.get("class_year")
        stream = data.get("stream")
        institution = data.get("institution")
        roll_number = data.get("roll_number")
        date_of_birth = data.get("date_of_birth")

    with _connection() as conn:
        cursor = conn.execute(
            """
            UPDATE students
            SET name = ?,
                age = ?,
                course = ?,
                mobile_number = ?,
                class_year = ?,
                stream = ?,
                institution = ?,
                roll_number = ?,
                date_of_birth = ?
            WHERE id = ?
            """,
            (
                name, age, course, mobile,
                class_year, stream, institution,
                roll_number, date_of_birth, student_id,
            ),
        )

        if cursor.rowcount == 0:
            return False

        return conn.execute(
            "SELECT * FROM students WHERE id = ?",
            (student_id,),
        ).fetchone()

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
    
def get_today_completed_tasks(student_id):
    """Count tasks completed today (India local date)."""
    with _connection() as conn:
        result = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM study_plans
            WHERE student_id = ?
            AND status = 'Completed'
            AND date(completed_at, '+5 hours', '+30 minutes')
                = date('now', '+5 hours', '+30 minutes')
            """,
            (student_id,),
        ).fetchone()

        return result["total"]
    
def claim_daily_quest_reward(student_id, reward_xp=20):
    """Award daily quest XP only once per student per day."""
    with _connection() as conn:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO daily_quest_claims
            (student_id, quest_date, reward_xp)
            VALUES (?, date('now', '+5 hours 30 minutes'), ?)
            """,
            (student_id, reward_xp),
        )

        if cursor.rowcount == 0:
            return False

        conn.execute(
            """
            INSERT OR IGNORE INTO study_gardens (student_id)
            VALUES (?)
            """,
            (student_id,),
        )

        conn.execute(
            """
            UPDATE study_gardens
            SET xp = xp + ?
            WHERE student_id = ?
            """,
            (reward_xp, student_id),
        )

        return True
    
def delete_study_plan(student_id, plan_id):
    """Delete a pending study task belonging to the student."""
    with _connection() as conn:
        cursor = conn.execute(
            """
            DELETE FROM study_plans
            WHERE id = ?
            AND student_id = ?
            AND status != 'Completed'
            """,
            (plan_id, student_id),
        )
        return cursor.rowcount > 0


# --- Study Garden -------------------------------------------------------------------

def initialize_study_garden(student_id):
    """Initialize a student's study garden."""
    with _connection() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO study_gardens (student_id) VALUES (?)
            """,
            (student_id,),
        )


def update_study_garden(student_id, xp, total_tasks_completed):
    """Update a student's study garden stats."""
    with _connection() as conn:
        conn.execute(
            """
            UPDATE study_gardens
            SET xp = ?, total_tasks_completed = ?
            WHERE student_id = ?
            """,
            (xp, total_tasks_completed, student_id),
        )



def get_study_garden(student_id):
    """Get or create a student's study garden."""
    with _connection() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO study_gardens
            (student_id, xp, total_tasks_completed)
            VALUES (?, 0, 0)
            """,
            (student_id,),
        )

        garden = conn.execute(
            """
            SELECT * FROM study_gardens
            WHERE student_id = ?
            """,
            (student_id,),
        ).fetchone()

        return garden

def update_study_streak(student_id):
    """Update a student's daily study streak."""
    with _connection() as conn:
        today = conn.execute(
            "SELECT date('now', '+5 hours', '+30 minutes')"
        ).fetchone()[0]

        yesterday = conn.execute(
            "SELECT date('now', '+5 hours', '+30 minutes', '-1 day')"
        ).fetchone()[0]

        conn.execute(
            """
            INSERT OR IGNORE INTO study_streaks (student_id)
            VALUES (?)
            """,
            (student_id,),
        )

        streak = conn.execute(
            """
            SELECT * FROM study_streaks
            WHERE student_id = ?
            """,
            (student_id,),
        ).fetchone()

        if streak["last_active_date"] == today:
            return

        if streak["last_active_date"] == yesterday:
            new_streak = streak["current_streak"] + 1
        else:
            new_streak = 1

        longest_streak = max(new_streak, streak["longest_streak"])

        conn.execute(
            """
            UPDATE study_streaks
            SET current_streak = ?,
                longest_streak = ?,
                last_active_date = ?
            WHERE student_id = ?
            """,
            (new_streak, longest_streak, today, student_id),
        )


def complete_study_plan(student_id, plan_id, xp_reward=10):
    """Complete a study task and award XP only once."""
    with _connection() as conn:
        cursor = conn.execute(
            """
            UPDATE study_plans
            SET status = 'Completed',
                completed_at = CURRENT_TIMESTAMP
            WHERE id = ?
            AND student_id = ?
            AND status != 'Completed'
            """,
            (plan_id, student_id),
        )

        if cursor.rowcount == 0:
            return False

        conn.execute(
            """
            INSERT OR IGNORE INTO study_gardens (student_id)
            VALUES (?)
            """,
            (student_id,),
        )

        conn.execute(
            """
            UPDATE study_gardens
            SET xp = xp + ?,
                total_tasks_completed = total_tasks_completed + 1
            WHERE student_id = ?
            """,
            (xp_reward, student_id),
        )

    update_study_streak(student_id)
    return True


def get_study_streak(student_id):
    """Get a student's current and longest study streak."""
    with _connection() as conn:
        streak = conn.execute(
            """
            SELECT current_streak, longest_streak, last_active_date
            FROM study_streaks
            WHERE student_id = ?
            """,
            (student_id,),
        ).fetchone()

        if streak is None:
            return {
                "current_streak": 0,
                "longest_streak": 0,
                "last_active_date": None,
            }

        return dict(streak)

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
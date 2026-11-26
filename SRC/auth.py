
import sqlite3
import bcrypt
import re

from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "DATABASE"
DATABASE_PATH = DATABASE_DIR / "users.db"


def get_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    return conn


# --------------------------------------------------
# DATABASE INITIALIZATION + MIGRATION
# --------------------------------------------------

def initialize_users_database():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'employee',
                created_at TEXT NOT NULL,
                status TEXT DEFAULT 'ACTIVE'
            )
        """)

        # Existing database migration
        columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        ]

        if "status" not in columns:

            conn.execute("""
                ALTER TABLE users
                ADD COLUMN status TEXT DEFAULT 'ACTIVE'
            """)

        conn.commit()


# --------------------------------------------------
# REGISTER EMPLOYEE
# --------------------------------------------------

def register_user(username, email, password):

    initialize_users_database()

    username = username.strip()
    email = email.strip().lower()

    if not username:
        return False, "Username is required."

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Please enter a valid email address."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    try:

        with get_connection() as conn:

            conn.execute("""
                INSERT INTO users
                (username, email, password, role, created_at, status)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                username,
                email,
                hashed_password.decode("utf-8"),
                "employee",
                datetime.now().isoformat(),
                "PENDING"
            ))

            conn.commit()

        return True, "Registration successful! Waiting for admin approval."

    except sqlite3.IntegrityError:

        return False, "This email is already registered."


# --------------------------------------------------
# LOGIN
# --------------------------------------------------

def login_user(email, password):

    initialize_users_database()

    email = email.strip().lower()

    with get_connection() as conn:

        user = conn.execute("""
            SELECT id, username, email, password, role, status
            FROM users
            WHERE email = ?
        """, (email,)).fetchone()

    if user is None:
        return False, "Invalid email or password."

    stored_password = user["password"].encode("utf-8")

    if not bcrypt.checkpw(
        password.encode("utf-8"),
        stored_password
    ):
        return False, "Invalid email or password."

    status = user["status"]

    if status == "PENDING":
        return False, "Your account is waiting for admin approval."

    if status == "BLOCKED":
        return False, "Your account has been blocked. Contact admin."

    if status == "REJECTED":
        return False, "Your registration request was rejected."

    return True, {
        "id": user["id"],
        "username": user["username"],
        "email": user["email"],
        "role": user["role"],
        "status": status
    }


# --------------------------------------------------
# ADMIN VERIFICATION
# --------------------------------------------------

def is_admin(admin_user_id):

    initialize_users_database()

    with get_connection() as conn:

        user = conn.execute("""
            SELECT id
            FROM users
            WHERE id = ?
            AND role = 'admin'
            AND status = 'ACTIVE'
        """, (admin_user_id,)).fetchone()

    return user is not None


# --------------------------------------------------
# GET PENDING EMPLOYEES
# --------------------------------------------------

def get_pending_users(admin_user_id):

    if not is_admin(admin_user_id):
        return []

    with get_connection() as conn:

        users = conn.execute("""
            SELECT id, username, email, created_at, status
            FROM users
            WHERE role = 'employee'
            AND status = 'PENDING'
            ORDER BY id DESC
        """).fetchall()

    return [dict(user) for user in users]


# --------------------------------------------------
# GET ALL EMPLOYEES
# --------------------------------------------------

def get_all_employees(admin_user_id):

    if not is_admin(admin_user_id):
        return []

    with get_connection() as conn:

        users = conn.execute("""
            SELECT id, username, email, created_at, status
            FROM users
            WHERE role = 'employee'
            ORDER BY id DESC
        """).fetchall()

    return [dict(user) for user in users]


# --------------------------------------------------
# APPROVE EMPLOYEE
# --------------------------------------------------

def approve_employee(admin_user_id, employee_id):

    if not is_admin(admin_user_id):
        return False, "Admin access required."

    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE users
            SET status = 'ACTIVE'
            WHERE id = ?
            AND role = 'employee'
            AND status = 'PENDING'
        """, (employee_id,))

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Pending employee not found."

    return True, "Employee approved successfully!"


# --------------------------------------------------
# REJECT EMPLOYEE
# --------------------------------------------------

def reject_employee(admin_user_id, employee_id):

    if not is_admin(admin_user_id):
        return False, "Admin access required."

    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE users
            SET status = 'REJECTED'
            WHERE id = ?
            AND role = 'employee'
            AND status = 'PENDING'
        """, (employee_id,))

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Pending employee not found."

    return True, "Employee registration rejected."


# --------------------------------------------------
# BLOCK EMPLOYEE
# --------------------------------------------------

def block_employee(admin_user_id, employee_id):

    if not is_admin(admin_user_id):
        return False, "Admin access required."

    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE users
            SET status = 'BLOCKED'
            WHERE id = ?
            AND role = 'employee'
            AND status = 'ACTIVE'
        """, (employee_id,))

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Active employee not found."

    return True, "Employee blocked successfully!"


# --------------------------------------------------
# UNBLOCK EMPLOYEE
# --------------------------------------------------

def unblock_employee(admin_user_id, employee_id):

    if not is_admin(admin_user_id):
        return False, "Admin access required."

    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE users
            SET status = 'ACTIVE'
            WHERE id = ?
            AND role = 'employee'
            AND status = 'BLOCKED'
        """, (employee_id,))

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Blocked employee not found."

    return True, "Employee access restored successfully!"


# --------------------------------------------------
# RESET PASSWORD
# --------------------------------------------------

def reset_password(email, new_password):

    initialize_users_database()

    email = email.strip().lower()

    if len(new_password) < 8:
        return False, "Password must contain at least 8 characters."

    hashed_password = bcrypt.hashpw(
        new_password.encode("utf-8"),
        bcrypt.gensalt()
    )

    with get_connection() as conn:

        cursor = conn.execute("""
            UPDATE users
            SET password = ?
            WHERE email = ?
        """, (
            hashed_password.decode("utf-8"),
            email
        ))

        if cursor.rowcount == 0:
            return False, "Email is not registered."

        conn.commit()

    return True, "Password reset successfully!"


# --------------------------------------------------
# EMPLOYEE ARCHIVE MANAGEMENT
# --------------------------------------------------

def initialize_employee_archive():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS archived_employees (
                archive_id INTEGER PRIMARY KEY AUTOINCREMENT,
                old_user_id INTEGER NOT NULL,
                username TEXT NOT NULL,
                email TEXT NOT NULL,
                removed_at TEXT NOT NULL,
                deleted_at TEXT,
                archive_status TEXT DEFAULT 'RETAINED'
            )
        """)

        conn.commit()


def remove_employee(admin_user_id, employee_id):

    initialize_employee_archive()

    with get_connection() as conn:

        admin = conn.execute("""
            SELECT id FROM users
            WHERE id = ? AND role = 'admin' AND status = 'ACTIVE'
        """, (admin_user_id,)).fetchone()

        if not admin:
            return False, "Admin permission denied."

        employee = conn.execute("""
            SELECT id, username, email, role
            FROM users
            WHERE id = ? AND role = 'employee'
        """, (employee_id,)).fetchone()

        if not employee:
            return False, "Employee not found."

        conn.execute("""
            INSERT INTO archived_employees
            (old_user_id, username, email, removed_at)
            VALUES (?, ?, ?, ?)
        """, (
            employee["id"],
            employee["username"],
            employee["email"],
            datetime.now().isoformat(timespec="seconds")
        ))

        conn.execute("""
            DELETE FROM users
            WHERE id = ? AND role = 'employee'
        """, (employee_id,))

        conn.commit()

    return True, "Employee removed. Previous data retained safely."

# --------------------------------------------------
# MARK ARCHIVED EMPLOYEE DATA AS PERMANENTLY DELETED
# --------------------------------------------------

def mark_archive_permanently_deleted(admin_user_id, old_user_id):

    initialize_employee_archive()

    with get_connection() as conn:

        admin = conn.execute("""
            SELECT id FROM users
            WHERE id = ?
            AND role = 'admin'
            AND status = 'ACTIVE'
        """, (admin_user_id,)).fetchone()

        if not admin:
            return False, "Admin permission denied."

        cursor = conn.execute("""
            UPDATE archived_employees
            SET archive_status = 'DELETED',
                deleted_at = ?
            WHERE old_user_id = ?
            AND archive_status = 'RETAINED'
        """, (
            datetime.now().isoformat(timespec="seconds"),
            old_user_id
        ))

        if cursor.rowcount == 0:
            return False, "Retained archive not found."

        conn.commit()

    return True, "Archive marked as permanently deleted."

# --------------------------------------------------
# TEST
# --------------------------------------------------

if __name__ == "__main__":

    initialize_users_database()

    print("User Database Created Successfully!")
    print("Database:", DATABASE_PATH)
def get_archived_employees(admin_user_id):
    initialize_employee_archive()

    with get_connection() as conn:
        conn.row_factory = sqlite3.Row

        admin = conn.execute("""
            SELECT id FROM users
            WHERE id = ?
              AND role = 'admin'
              AND status = 'ACTIVE'
        """, (admin_user_id,)).fetchone()

        if not admin:
            return []

        rows = conn.execute("""
            SELECT
                archive_id,
                old_user_id,
                username,
                email,
                removed_at,
                archive_status
            FROM archived_employees
            ORDER BY archive_id DESC
        """).fetchall()

        return [dict(row) for row in rows]
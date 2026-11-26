import sqlite3
import json

from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "DATABASE"
DATABASE_PATH = DATABASE_DIR / "chat_history.db"


def get_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                sources TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            )
        """)

        columns = [
            row[1]
            for row in cursor.execute(
                "PRAGMA table_info(conversations)"
            ).fetchall()
        ]

        if "user_id" not in columns:
            cursor.execute(
                "ALTER TABLE conversations ADD COLUMN user_id INTEGER"
            )

        conn.commit()


def create_conversation(user_id, title="New Chat"):
    initialize_database()
    created_at = datetime.now().isoformat()

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO conversations (user_id, title, created_at)
            VALUES (?, ?, ?)
        """, (user_id, title, created_at))

        conversation_id = cursor.lastrowid
        conn.commit()

    return conversation_id


def save_message(
    conversation_id,
    user_id,
    role,
    content,
    sources=None
):
    created_at = datetime.now().isoformat()
    sources_json = json.dumps(sources or [])

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO messages
                (conversation_id, role, content, sources, created_at)
            SELECT id, ?, ?, ?, ?
            FROM conversations
            WHERE id = ? AND user_id = ?
        """, (
            role,
            content,
            sources_json,
            created_at,
            conversation_id,
            user_id
        ))

        if cursor.rowcount == 0:
            raise ValueError("Conversation not found or access denied.")

        conn.commit()


def get_conversations(user_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, title, created_at
            FROM conversations
            WHERE user_id = ?
            ORDER BY id DESC
        """, (user_id,))
        return cursor.fetchall()


def get_messages(conversation_id, user_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT m.role, m.content, m.sources
            FROM messages m
            INNER JOIN conversations c
                ON m.conversation_id = c.id
            WHERE c.id = ? AND c.user_id = ?
            ORDER BY m.id ASC
        """, (conversation_id, user_id))
        rows = cursor.fetchall()

    messages = []
    for role, content, sources in rows:
        messages.append({
            "role": role,
            "content": content,
            "sources": json.loads(sources or "[]")
        })

    return messages


def update_conversation_title(conversation_id, user_id, title):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE conversations
            SET title = ?
            WHERE id = ? AND user_id = ?
        """, (title, conversation_id, user_id))
        conn.commit()
        return cursor.rowcount > 0


def delete_conversation(conversation_id, user_id):
    with get_connection() as conn:
        cursor = conn.cursor()

        # Delete child rows explicitly for compatibility with older DB schemas.
        cursor.execute("""
            DELETE FROM messages
            WHERE conversation_id = ?
              AND conversation_id IN (
                  SELECT id
                  FROM conversations
                  WHERE id = ? AND user_id = ?
              )
        """, (conversation_id, conversation_id, user_id))

        cursor.execute("""
            DELETE FROM conversations
            WHERE id = ? AND user_id = ?
        """, (conversation_id, user_id))

        deleted = cursor.rowcount > 0
        conn.commit()
        return deleted


if __name__ == "__main__":
    initialize_database()
    print("User-wise Chat History Database Ready!")


# --------------------------------------------------
# PERMANENTLY DELETE ARCHIVED EMPLOYEE CHAT HISTORY
# --------------------------------------------------

def permanently_delete_archived_employee_chats(
    admin_user_id,
    old_user_id
):
    old_user_id = int(old_user_id)

    if old_user_id <= 0:
        return False, "Invalid employee ID."

    users_db = DATABASE_DIR / "users.db"

    # Verify admin and retained archive in users.db.
    with sqlite3.connect(users_db) as conn:
        admin = conn.execute("""
            SELECT id
            FROM users
            WHERE id = ?
              AND role = 'admin'
              AND status = 'ACTIVE'
        """, (admin_user_id,)).fetchone()

        if not admin:
            return False, "Admin permission denied."

        archived = conn.execute("""
            SELECT archive_id
            FROM archived_employees
            WHERE old_user_id = ?
              AND archive_status = 'RETAINED'
        """, (old_user_id,)).fetchone()

        if not archived:
            return False, "Employee archive not found."

    # Delete messages first, then parent conversations.
    # This works even if an older messages table lacks ON DELETE CASCADE.
    try:
        with get_connection() as conn:
            conversation_ids = [
                row[0]
                for row in conn.execute("""
                    SELECT id
                    FROM conversations
                    WHERE user_id = ?
                """, (old_user_id,)).fetchall()
            ]

            if conversation_ids:
                placeholders = ",".join("?" for _ in conversation_ids)

                conn.execute(
                    f"""
                    DELETE FROM messages
                    WHERE conversation_id IN ({placeholders})
                    """,
                    conversation_ids
                )

                conn.execute("""
                    DELETE FROM conversations
                    WHERE user_id = ?
                """, (old_user_id,))

            conn.commit()

    except sqlite3.Error as error:
        return False, f"Unable to delete employee chat history: {error}"

    return True, "Archived employee chat history deleted."

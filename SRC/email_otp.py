
import os
import re
import ssl
import smtplib
import secrets
import hashlib
import hmac
import sqlite3

from pathlib import Path
from datetime import datetime, timedelta
from email.message import EmailMessage
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "DATABASE"
DATABASE_PATH = DATABASE_DIR / "users.db"

load_dotenv(BASE_DIR / ".env")


def initialize_otp_database():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS otp_verifications (
                email TEXT PRIMARY KEY,
                otp_hash TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                attempts INTEGER DEFAULT 0
            )
        """)
        conn.commit()


def send_otp_email(email):
    initialize_otp_database()

    sender_email = os.getenv("EMAIL_ADDRESS")
    app_password = os.getenv("EMAIL_APP_PASSWORD")

    if not sender_email or not app_password:
        return False, "Email configuration missing in .env"

    email = email.strip().lower()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Invalid email address."

    otp = f"{secrets.randbelow(1000000):06d}"
    otp_hash = hashlib.sha256(otp.encode()).hexdigest()
    expires_at = (datetime.now() + timedelta(minutes=5)).isoformat()

    message = EmailMessage()
    message["Subject"] = "Enterprise IT Assistant - Login OTP"
    message["From"] = sender_email
    message["To"] = email

    message.set_content(f"""
Hello,

Your login verification OTP is: {otp}

This OTP expires in 5 minutes.

Do not share this OTP with anyone.

Enterprise IT Knowledge Assistant
""")

    try:
        context = ssl.create_default_context()

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls(context=context)
            server.login(sender_email, app_password)
            server.send_message(message)

        with sqlite3.connect(DATABASE_PATH) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO otp_verifications
                (email, otp_hash, expires_at, attempts)
                VALUES (?, ?, ?, 0)
            """, (email, otp_hash, expires_at))
            conn.commit()

        return True, "OTP sent successfully to your email."

    except Exception:
        return False, "Unable to send OTP. Check email configuration."


def verify_otp(email, entered_otp):
    initialize_otp_database()

    email = email.strip().lower()
    entered_otp = entered_otp.strip()

    if not re.fullmatch(r"\d{6}", entered_otp):
        return False, "Enter a valid 6-digit OTP."

    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT otp_hash, expires_at, attempts
            FROM otp_verifications
            WHERE email = ?
        """, (email,))

        record = cursor.fetchone()

        if record is None:
            return False, "OTP not found. Please request a new OTP."

        stored_hash, expiry, attempts = record

        if datetime.now() > datetime.fromisoformat(expiry):
            conn.execute(
                "DELETE FROM otp_verifications WHERE email = ?",
                (email,)
            )
            conn.commit()
            return False, "OTP expired. Request a new OTP."

        if attempts >= 5:
            conn.execute(
                "DELETE FROM otp_verifications WHERE email = ?",
                (email,)
            )
            conn.commit()
            return False, "Maximum attempts reached. Request a new OTP."

        entered_hash = hashlib.sha256(
            entered_otp.encode()
        ).hexdigest()

        if not hmac.compare_digest(stored_hash, entered_hash):
            conn.execute("""
                UPDATE otp_verifications
                SET attempts = attempts + 1
                WHERE email = ?
            """, (email,))
            conn.commit()
            return False, "Incorrect OTP."

        conn.execute(
            "DELETE FROM otp_verifications WHERE email = ?",
            (email,)
        )
        conn.commit()

    return True, "OTP verified successfully!"


if __name__ == "__main__":
    initialize_otp_database()
    print("OTP Verification Database Ready!")


import sqlite3
import uuid

from pathlib import Path
from datetime import datetime, timezone


# Database location
BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "workforce.db"


def get_approval_connection():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    return sqlite3.connect(DB_PATH)


def init_approval_table():

    connection = get_approval_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quotation_approvals (

            id TEXT PRIMARY KEY,

            customer_name TEXT NOT NULL,

            decision TEXT NOT NULL,

            reviewer TEXT NOT NULL,

            comments TEXT,

            created_at TEXT NOT NULL

        )
    """)

    connection.commit()
    connection.close()


def save_approval(
    customer_name: str,
    decision: str,
    reviewer: str,
    comments: str = ""
) -> str:

    if decision not in ["approved", "rejected"]:
        raise ValueError("Invalid approval decision.")

    if not reviewer.strip():
        raise ValueError("Reviewer name is required.")

    approval_id = str(uuid.uuid4())

    created_at = datetime.now(
        timezone.utc
    ).isoformat()

    connection = get_approval_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO quotation_approvals (
            id,
            customer_name,
            decision,
            reviewer,
            comments,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        approval_id,
        customer_name,
        decision,
        reviewer,
        comments,
        created_at
    ))

    connection.commit()
    connection.close()

    return approval_id


def get_latest_approval(customer_name: str):

    connection = get_approval_connection()

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM quotation_approvals
        WHERE customer_name = ?
        ORDER BY created_at DESC
        LIMIT 1
    """, (customer_name,))

    result = cursor.fetchone()

    connection.close()

    return dict(result) if result else None


# Initialise approval database table
init_approval_table()

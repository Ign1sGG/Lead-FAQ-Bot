import sqlite3
from pathlib import Path


def init_db(db_path: str) -> None:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tg_user_id INTEGER NOT NULL,
                tg_username TEXT,
                client_name TEXT NOT NULL,
                contact_info TEXT NOT NULL,
                task_description TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def save_lead(
    db_path: str,
    tg_user_id: int,
    tg_username: str | None,
    client_name: str,
    contact_info: str,
    task_description: str,
) -> int:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO leads (
                tg_user_id, tg_username, client_name, contact_info, task_description
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                tg_user_id,
                tg_username,
                client_name.strip(),
                contact_info.strip(),
                task_description.strip(),
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)
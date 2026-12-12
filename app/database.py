import sqlite3
from datetime import datetime
from app.config import settings

def connect():
    conn = sqlite3.connect(settings.database_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL, answer TEXT NOT NULL,
            mode TEXT NOT NULL, created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL, chunks INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )""")

def save_conversation(question, answer, mode):
    with connect() as conn:
        conn.execute(
            "INSERT INTO conversations(question,answer,mode,created_at) VALUES(?,?,?,?)",
            (question, answer, mode, datetime.now().isoformat(timespec="seconds"))
        )

def list_conversations(limit=50):
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM conversations ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()

def save_document(filename, chunks):
    with connect() as conn:
        conn.execute(
            "INSERT INTO documents(filename,chunks,created_at) VALUES(?,?,?)",
            (filename, chunks, datetime.now().isoformat(timespec="seconds"))
        )

def list_documents():
    with connect() as conn:
        return conn.execute("SELECT * FROM documents ORDER BY id DESC").fetchall()

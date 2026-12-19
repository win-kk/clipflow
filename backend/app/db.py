import os, sqlite3
from .core import DATA_DIR

os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "clipflow.sqlite3")

def connect():
    db = sqlite3.connect(DB_PATH, timeout=20)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY, url TEXT NOT NULL, title TEXT, status TEXT NOT NULL,
            format TEXT NOT NULL, quality TEXT NOT NULL, progress REAL DEFAULT 0,
            filename TEXT, error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        )""")

def list_jobs(limit=50):
    with connect() as db:
        rows = db.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]

def get_job(job_id):
    with connect() as db:
        row = db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        return dict(row) if row else None

def save_job(job):
    with connect() as db:
        db.execute("""INSERT OR REPLACE INTO jobs
        (id,url,title,status,format,quality,progress,filename,error,created_at,updated_at)
        VALUES (:id,:url,:title,:status,:format,:quality,:progress,:filename,:error,:created_at,:updated_at)""", job)

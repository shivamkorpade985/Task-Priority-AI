import sqlite3
import json
from datetime import datetime
from contextlib import contextmanager
from config import BASE_DIR
import os

DB_PATH = os.path.join(BASE_DIR, "data", "tasks.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id TEXT PRIMARY KEY,
    task TEXT NOT NULL,
    deadline TEXT,
    time_str TEXT,
    priority_score REAL DEFAULT 0.0,
    priority_level TEXT DEFAULT 'LOW',
    reason TEXT DEFAULT '',
    features TEXT DEFAULT '[]',
    source TEXT DEFAULT 'chat',
    done BOOLEAN DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS analytics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    input_text TEXT NOT NULL,
    tasks TEXT NOT NULL,
    features TEXT NOT NULL,
    output TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task TEXT NOT NULL,
    done BOOLEAN DEFAULT 0,
    ignored BOOLEAN DEFAULT 0,
    timestamp TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    features TEXT NOT NULL,
    score REAL NOT NULL,
    timestamp TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_tasks_done ON tasks(done);
CREATE INDEX IF NOT EXISTS idx_tasks_level ON tasks(priority_level);
CREATE INDEX IF NOT EXISTS idx_analytics_timestamp ON analytics(timestamp);
CREATE INDEX IF NOT EXISTS idx_history_task ON history(task);
"""


@contextmanager
def get_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.executescript(SCHEMA)
        conn.commit()


def migrate_from_json():
    """One-time migration from JSON files to SQLite."""
    from utils.helpers import load_tasks
    
    init_db()
    
    # Migrate tasks.json
    try:
        old_tasks = load_tasks()
        if old_tasks:
            with get_db() as conn:
                for tid, task in old_tasks.items():
                    conn.execute("""
                        INSERT OR REPLACE INTO tasks 
                        (id, task, deadline, time_str, priority_score, priority_level, 
                         reason, features, source, done, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        tid, task.get("task", ""), task.get("deadline"),
                        task.get("time_str"), task.get("priority_score", 0.0),
                        task.get("priority_level", "LOW"), task.get("reason", ""),
                        json.dumps(task.get("features", [])), task.get("source", "chat"),
                        task.get("done", False), task.get("created_at", ""),
                        task.get("updated_at", "")
                    ))
                conn.commit()
                print(f"Migrated {len(old_tasks)} tasks from JSON")
    except Exception as e:
        print(f"Task migration skipped: {e}")
    
    # Migrate analytics.json
    try:
        analytics_file = os.path.join(BASE_DIR, "data", "analytics.json")
        if os.path.exists(analytics_file):
            with open(analytics_file) as f:
                records = json.load(f)
            if records:
                with get_db() as conn:
                    for r in records:
                        conn.execute("""
                            INSERT INTO analytics (timestamp, input_text, tasks, features, output)
                            VALUES (?, ?, ?, ?, ?)
                        """, (
                            r["timestamp"], r["input"],
                            json.dumps(r.get("tasks", [])),
                            json.dumps(r.get("features", [])),
                            json.dumps(r.get("output", []))
                        ))
                    conn.commit()
                    print(f"Migrated {len(records)} analytics records")
    except Exception as e:
        print(f"Analytics migration skipped: {e}")


# Initialize on import
init_db()
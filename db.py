import sqlite3
import sys
from pathlib import Path

# Build a safe path for both Python and PyInstaller
def resource_path(relative_path: str) -> Path:
    # When running as a PyInstaller bundle
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / relative_path
    # When running normally (python main.py)
    return Path(__file__).parent / relative_path

DB_PATH = resource_path("inventory.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    with conn:
        schema_path = resource_path("schema.sql")
        schema = schema_path.read_text(encoding="utf-8")
        conn.executescript(schema)
    conn.close()

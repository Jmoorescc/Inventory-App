CREATE TABLE IF NOT EXISTS tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    date_acquired_month INTEGER NOT NULL,
    date_acquired_year INTEGER NOT NULL,
    tag_id INTEGER,
    status TEXT NOT NULL CHECK (status IN ('IN_STORAGE', 'REMOVED')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (tag_id) REFERENCES tags(id)
);

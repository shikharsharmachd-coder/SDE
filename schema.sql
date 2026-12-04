-- Local SQLite schema for Student Academic Record System.
-- app.py creates this database automatically as students.db beside itself.

CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_number TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    department TEXT NOT NULL,
    semester INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 12),
    cgpa REAL NOT NULL CHECK (cgpa BETWEEN 0 AND 10),
    attendance REAL NOT NULL DEFAULT 0 CHECK (attendance BETWEEN 0 AND 100),
    email TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_students_roll_number ON students (roll_number);
CREATE INDEX IF NOT EXISTS idx_students_department ON students (department);

"""SQLite storage for the demo. One file, created on first start."""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

# On Vercel only /tmp is writable, and it is emptied whenever the server restarts:
# the demo then starts again from the sample packs.
if os.environ.get("VERCEL"):
    DB_PATH = Path("/tmp/demo.db")
else:
    DB_PATH = Path(__file__).resolve().parent.parent / "demo.db"
START_CREDITS = 20

SCHEMA = """
CREATE TABLE IF NOT EXISTS packs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    expert TEXT NOT NULL,
    region TEXT NOT NULL,
    topic TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    price INTEGER NOT NULL DEFAULT 1,
    credential TEXT NOT NULL DEFAULT '',
    samples TEXT NOT NULL DEFAULT '[]',
    published INTEGER NOT NULL DEFAULT 0
);
CREATE VIRTUAL TABLE IF NOT EXISTS passages USING fts5(
    text, pack_id UNINDEXED, source UNINDEXED, tokenize = 'porter unicode61'
);
CREATE TABLE IF NOT EXISTS wallet (id INTEGER PRIMARY KEY CHECK (id = 1), credits INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pack_id INTEGER NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    credits INTEGER NOT NULL,
    channel TEXT NOT NULL,
    phase_id INTEGER,
    need_id INTEGER,
    why TEXT NOT NULL DEFAULT '',
    created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    team TEXT NOT NULL DEFAULT '',
    created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS phases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    position INTEGER NOT NULL,
    name TEXT NOT NULL,
    summary TEXT NOT NULL DEFAULT '',
    questions TEXT NOT NULL DEFAULT '[]',
    done INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS needs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phase_id INTEGER NOT NULL,
    position INTEGER NOT NULL,
    name TEXT NOT NULL,
    covered_by TEXT NOT NULL DEFAULT '',
    question TEXT NOT NULL DEFAULT '',
    experts TEXT NOT NULL DEFAULT '[]',
    selected TEXT NOT NULL DEFAULT '[]',
    requested INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pack_id INTEGER NOT NULL,
    question_id INTEGER,
    rating INTEGER NOT NULL,
    comment TEXT NOT NULL DEFAULT '',
    author TEXT NOT NULL DEFAULT 'You',
    seeded INTEGER NOT NULL DEFAULT 0,
    created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS wanted (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project TEXT NOT NULL,
    phase TEXT NOT NULL,
    question TEXT NOT NULL,
    created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS access_keys (
    key TEXT PRIMARY KEY,
    pack_id INTEGER NOT NULL,
    created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS pack_files (
    pack_id INTEGER NOT NULL,
    path TEXT NOT NULL,
    body TEXT NOT NULL,
    updated TEXT NOT NULL,
    PRIMARY KEY (pack_id, path)
);
CREATE TABLE IF NOT EXISTS project_keys (
    key TEXT PRIMARY KEY,
    project_id INTEGER NOT NULL,
    created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS interview (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pack_id INTEGER NOT NULL,
    question TEXT NOT NULL,
    answer TEXT
);
"""


# Columns added after the first version of the demo; added to an older demo.db on start.
MIGRATIONS = [
    ("needs", "selected", "TEXT NOT NULL DEFAULT '[]'"),
    ("packs", "agent_url", "TEXT NOT NULL DEFAULT ''"),   # the expert's own agent, if they use one
    ("packs", "sync_path", "TEXT NOT NULL DEFAULT ''"),   # a folder the pack is synced from
    ("questions", "confidence", "TEXT NOT NULL DEFAULT ''"),
    ("questions", "outside", "INTEGER NOT NULL DEFAULT 0"),
    ("questions", "check_advised", "INTEGER NOT NULL DEFAULT 0"),
    ("questions", "answered_by", "TEXT NOT NULL DEFAULT ''"),
]


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init() -> None:
    with connect() as con:
        con.executescript(SCHEMA)
        for table, column, kind in MIGRATIONS:
            if column not in [r["name"] for r in con.execute(f"PRAGMA table_info({table})")]:
                con.execute(f"ALTER TABLE {table} ADD COLUMN {column} {kind}")
        con.execute("INSERT OR IGNORE INTO wallet (id, credits) VALUES (1, ?)", (START_CREDITS,))

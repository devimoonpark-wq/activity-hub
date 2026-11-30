
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "activity_hub.db"


def get_connection():
    DATA_DIR.mkdir(exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    connection = get_connection()

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS universities (
                university_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL COLLATE NOCASE UNIQUE,
                location TEXT,
                contact TEXT,
                department TEXT,
                status TEXT DEFAULT 'Developing',
                objective TEXT
            );

            CREATE TABLE IF NOT EXISTS collaborations (
                collaboration_id INTEGER PRIMARY KEY,
                university_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                collaboration_type TEXT,
                planned_date TEXT,
                actual_date TEXT,
                status TEXT DEFAULT 'Planning',
                objective TEXT,
                outcome TEXT,
                UNIQUE (university_id, collaboration_id),
                FOREIGN KEY (university_id)
                    REFERENCES universities(university_id)
            );

            CREATE TABLE IF NOT EXISTS university_notes (
                note_id INTEGER PRIMARY KEY,
                university_id INTEGER NOT NULL,
                note_date TEXT NOT NULL,
                contact TEXT,
                communication_type TEXT,
                subject TEXT NOT NULL,
                note TEXT NOT NULL,
                next_action TEXT,
                follow_up_date TEXT,
                follow_up_status TEXT DEFAULT 'Open',
                collaboration_id INTEGER,
                FOREIGN KEY (university_id)
                    REFERENCES universities(university_id),
                FOREIGN KEY (university_id, collaboration_id)
                    REFERENCES collaborations(
                        university_id, collaboration_id
                    )
            );

            CREATE TABLE IF NOT EXISTS kpi_records (
                kpi_id INTEGER PRIMARY KEY,
                collaboration_id INTEGER NOT NULL,
                metric TEXT NOT NULL,
                value INTEGER NOT NULL CHECK (value >= 0),
                unit TEXT DEFAULT 'count',
                data_source TEXT,
                notes TEXT,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (collaboration_id, metric),
                FOREIGN KEY (collaboration_id)
                    REFERENCES collaborations(collaboration_id)
            );
        """)

        # Upgrade existing collaboration table safely
        columns = [
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(collaborations)"
            )
        ]

        if "actual_date" not in columns:
            connection.execute("""
                ALTER TABLE collaborations
                ADD COLUMN actual_date TEXT
            """)

        connection.commit()

    finally:
        connection.close()

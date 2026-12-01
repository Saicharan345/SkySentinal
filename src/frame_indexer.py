
import json
import os
import sqlite3


DATABASE_PATH = "data/sky_sentinel.db"


def create_database():
    """Create the SQLite database and required tables."""

    os.makedirs("data", exist_ok=True)

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.execute("""
            CREATE TABLE IF NOT EXISTS frames (
                frame_id TEXT PRIMARY KEY,
                timestamp_seconds REAL,
                image_path TEXT,
                analysis_json TEXT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS events (
                event_id TEXT PRIMARY KEY,
                frame_id TEXT,
                timestamp_seconds REAL,
                event_type TEXT,
                security_relevance TEXT,
                summary TEXT,
                objects_json TEXT,
                telemetry_json TEXT,
                FOREIGN KEY (frame_id)
                    REFERENCES frames(frame_id)
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_frames_timestamp
            ON frames(timestamp_seconds)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_timestamp
            ON events(timestamp_seconds)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_type
            ON events(event_type)
        """)

    print("Database and tables created successfully!")


def index_data(frame_analyses, events):
    """Store frame analyses and detected events in SQLite."""

    create_database()

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        for frame in frame_analyses:
            connection.execute("""
                INSERT OR REPLACE INTO frames
                (frame_id, timestamp_seconds, image_path, analysis_json)
                VALUES (?, ?, ?, ?)
            """, (
                frame["frame_id"],
                frame["timestamp_seconds"],
                frame["image_path"],
                json.dumps(frame["analysis"])
            ))

        for event in events:
            connection.execute("""
                INSERT OR REPLACE INTO events
                (event_id, frame_id, timestamp_seconds, event_type,
                 security_relevance, summary, objects_json, telemetry_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                event["event_id"],
                event["frame_id"],
                event["timestamp_seconds"],
                event["event_type"],
                event["security_relevance"],
                event["summary"],
                json.dumps(event["objects"]),
                json.dumps(event["telemetry"])
            ))

    print("Frame analyses and events indexed successfully!")


def get_all_events():
    """Retrieve all indexed events."""

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT * FROM events
            ORDER BY timestamp_seconds
        """).fetchall()

        return [dict(row) for row in rows]

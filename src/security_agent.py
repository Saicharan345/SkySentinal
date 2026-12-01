
import json
import os
import sqlite3

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

DATABASE_PATH = "data/sky_sentinel.db"


@tool
def get_all_events() -> str:
    """Retrieve all security events stored in the SkySentinel database."""

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT * FROM events
            ORDER BY timestamp_seconds
        """).fetchall()

    return json.dumps([dict(row) for row in rows], indent=2)


@tool
def search_events_by_object(category: str) -> str:
    """Find security events containing an object category such as person or vehicle."""

    category = category.strip().lower()

    with sqlite3.connect(DATABASE_PATH) as connection:
        rows = connection.execute("""
            SELECT event_id, frame_id, timestamp_seconds,
                   summary, objects_json
            FROM events
            WHERE LOWER(objects_json) LIKE ?
            ORDER BY timestamp_seconds
        """, (f'%"category": "{category}"%',)).fetchall()

    results = [
        {
            "event_id": row[0],
            "frame_id": row[1],
            "timestamp_seconds": row[2],
            "summary": row[3],
            "objects": json.loads(row[4])
        }
        for row in rows
    ]

    return json.dumps(results, indent=2)


@tool
def get_event_at_timestamp(timestamp_seconds: float) -> str:
    """Find the event closest to a requested video timestamp in seconds."""

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row

        row = connection.execute("""
            SELECT * FROM events
            ORDER BY ABS(timestamp_seconds - ?)
            LIMIT 1
        """, (timestamp_seconds,)).fetchone()

    if row is None:
        return "No events are stored in the database."

    return json.dumps(dict(row), indent=2)


def create_security_agent():
    """Initialize the Gemini-powered SkySentinel security agent."""

    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("GEMINI_MODEL")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing from .env")

    if not model_name:
        raise ValueError("GEMINI_MODEL is missing from .env")

    model = ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        temperature=0.2
    )

    tools = [
        get_all_events,
        search_events_by_object,
        get_event_at_timestamp
    ]

    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt=(
            "You are SkySentinel, a drone security analysis assistant. "
            "Answer questions using the database tools. "
            "Never invent events, objects, locations, or telemetry. "
            "If the database does not contain the requested information, "
            "say so. Distinguish object detection from confirmed threats. "
            "Keep answers clear and concise."
        )
    )

    return agent

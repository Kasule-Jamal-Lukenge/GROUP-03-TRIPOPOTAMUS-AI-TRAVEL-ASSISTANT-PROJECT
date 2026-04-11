import os
from agents import SQLiteSession

# Using a single database file for both conversation history and trip storage
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "tripopotamus.db")
DB_PATH = os.path.abspath(DB_PATH)


def get_session(user_id: str) -> SQLiteSession:
    """
        Return a SQLiteSession for the given user.
        The session stores full conversation history so agents can remember
        previous interactions with this user across runs.
    """
    session_id = f"user_{user_id.strip().lower()}"
    return SQLiteSession(session_id=session_id, db_path=DB_PATH)

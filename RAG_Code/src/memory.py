import sqlite3
import os
from datetime import datetime

class ChatMemory:
    def __init__(self, db_path: str = "chat_history.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialize the SQLite database table if it doesn't exist."""
        # Check if we can write to the directory
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            # Index for fast retrieval in production
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_session_id ON history(session_id)')
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"[ERROR] Database initialization failed: {e}")

    def get_last_interaction_time(self, session_id: str):
        """NEW: Check when the user last spoke to the bot."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                'SELECT timestamp FROM history WHERE session_id = ? ORDER BY id DESC LIMIT 1', 
                (session_id,)
            )
            row = cursor.fetchone()
            conn.close()
            
            if row:
                # Parse the string back to a datetime object
                try:
                    return datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S")
                except ValueError:
                    # Fallback if format varies
                    return datetime.now()
            return None
        except Exception as e:
            print(f"[ERROR] Time check failed: {e}")
            return None
    
    def add_message(self, session_id: str, role: str, content: str):
        """UPDATED: Save a message to the database with explicit timestamp."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            # Explicitly use Python's time to ensure consistency
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute(
                'INSERT INTO history (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)',
                (session_id, role, content, now)
            )
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"[ERROR] Failed to save message: {e}")

    def get_history(self, session_id: str, limit: int = 6):
        """UPDATED: Retrieve the last 'limit' messages (Default 6 = 3 exchanges)."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get last N messages (ordered by newest first)
            cursor.execute(
                '''SELECT role, content FROM history 
                   WHERE session_id = ? 
                   ORDER BY id DESC LIMIT ?''', 
                (session_id, limit)
            )
            rows = cursor.fetchall()
            conn.close()
            
            # Reverse to Chronological Order (Oldest -> Newest) for the LLM
            return rows[::-1]
        except Exception as e:
            print(f"[ERROR] Failed to retrieve history: {e}")
            return []

    def clear_history(self, session_id: str):
        """Clear history for a specific session."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM history WHERE session_id = ?', (session_id,))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"[ERROR] Failed to clear history: {e}")
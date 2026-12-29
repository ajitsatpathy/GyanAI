import sqlite3
import os
import json
from datetime import datetime, timedelta
from typing import Optional
from src.config import settings
from src.logger_config import setup_logger

logger = setup_logger(__name__)

class ConversationManager:
    def __init__(self):
        self.db_path = settings.db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        try:
            with self._get_conn() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY,
                        selected_topic TEXT,
                        last_active TIMESTAMP
                    )
                ''')
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS conversation_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        role TEXT,
                        content TEXT,
                        timestamp TIMESTAMP,
                        FOREIGN KEY(user_id) REFERENCES users(user_id)
                    )
                ''')
                conn.commit()
        except Exception as e:
            logger.error(f"Error initializing DB: {e}")

    def get_selected_topic(self, user_id: int) -> Optional[str]:
        try:
            with self._get_conn() as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT selected_topic FROM users WHERE user_id = ?', (user_id,))
                result = cursor.fetchone()
                return result[0] if result else None
        except Exception as e:
            logger.error(f"Error getting topic for user {user_id}: {e}")
            return None

    def set_selected_topic(self, user_id: int, topic_id: str):
        try:
            with self._get_conn() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO users (user_id, selected_topic, last_active)
                    VALUES (?, ?, ?)
                    ON CONFLICT(user_id) DO UPDATE SET
                    selected_topic = excluded.selected_topic,
                    last_active = excluded.last_active
                ''', (user_id, topic_id, datetime.now()))
                conn.commit()
        except Exception as e:
            logger.error(f"Error setting topic for user {user_id}: {e}")

    def add_message(self, user_id: int, role: str, content: str):
        try:
            with self._get_conn() as conn:
                cursor = conn.cursor()
                
                # Ensure user exists
                cursor.execute('''
                    INSERT OR IGNORE INTO users (user_id, last_active)
                    VALUES (?, ?)
                ''', (user_id, datetime.now()))
                
                cursor.execute('''
                    INSERT INTO conversation_history (user_id, role, content, timestamp)
                    VALUES (?, ?, ?, ?)
                ''', (user_id, role, content, datetime.now()))
                
                # Keep history size within limits
                cursor.execute('''
                    DELETE FROM conversation_history
                    WHERE id NOT IN (
                        SELECT id FROM conversation_history
                        WHERE user_id = ?
                        ORDER BY timestamp DESC
                        LIMIT ?
                    ) AND user_id = ?
                ''', (user_id, settings.memory.max_history * 2, user_id))
                
                conn.commit()
        except Exception as e:
            logger.error(f"Error adding message for user {user_id}: {e}")

    def get_history(self, user_id: int) -> list:
        try:
            with self._get_conn() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT role, content FROM conversation_history
                    WHERE user_id = ?
                    ORDER BY timestamp ASC
                ''', (user_id,))
                return [{"role": row[0], "content": row[1]} for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error getting history for user {user_id}: {e}")
            return []

    def clear_history(self, user_id: int):
        try:
            with self._get_conn() as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM conversation_history WHERE user_id = ?', (user_id,))
                conn.commit()
        except Exception as e:
            logger.error(f"Error clearing history for user {user_id}: {e}")

    def cleanup_old_conversations(self):
        cutoff_date = datetime.now() - timedelta(days=settings.memory.cleanup_days)
        try:
            with self._get_conn() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    DELETE FROM conversation_history
                    WHERE user_id IN (
                        SELECT user_id FROM users
                        WHERE last_active < ?
                    )
                ''', (cutoff_date,))
                conn.commit()
                logger.info("Cleaned up old conversations.")
        except Exception as e:
            logger.error(f"Error cleaning up old conversations: {e}")

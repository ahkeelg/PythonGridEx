import sqlite3
import logging
from typing import Optional, Tuple
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DBManager:

    #Singleton class to handle SQLite database interactions.
    #Demonstrates reading test data and writing test results.
    def __init__(self):
        self.conn = sqlite3.connect(Config.DB_NAME)
        self.cursor = self.conn.cursor()
        self._initialize_db()

    def _initialize_db(self):
        '''Creates necessary tables and seeds data if not present.'''
        # Table for Test Data (Credentials)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                password TEXT NOT NULL
            )
        ''')

        # Table for Logging Test Results
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS test_logs (
                run_id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_name TEXT,
                status TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Seed Data if empty (Free online source data)
        self.cursor.execute('SELECT count(*) FROM users')
        if self.cursor.fetchone()[0] == 0:
            logger.info("Seeding database with test data...")
            users = [
                ('standard_user', 'secret_sauce'),
                ('locked_out_user', 'secret_sauce'),
                ('problem_user', 'secret_sauce')
            ]
            self.cursor.executemany('INSERT INTO users (username, password) VALUES (?, ?)', users)
            self.conn.commit()

    def get_test_user(self, username_filter: str = 'standard_user') -> Optional[Tuple[str, str]]:
        '''Fetches a user tuple (username, password) from the DB.'''
        self.cursor.execute('SELECT username, password FROM users WHERE username = ?', (username_filter,))
        return self.cursor.fetchone()

    def log_result(self, test_name: str, status: str):
        '''Writes the test execution result back to the database.'''
        logger.info(f"Writing result to DB: {test_name} -> {status}")
        self.cursor.execute('INSERT INTO test_logs (test_name, status) VALUES (?, ?)', (test_name, status))
        self.conn.commit()

    def close(self):
        self.conn.close()
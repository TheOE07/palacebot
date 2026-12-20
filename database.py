import sqlite3

DB_FILE = "data/database.db"

def init_db():
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                timezone TEXT,
                birthday TEXT
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS reminders (
                reminder_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                channel_id INTEGER NOT NULL,
                message TEXT,
                reminder_time INTEGER NOT NULL
            )
        ''')

def add_reminder(user_id, channel_id, message, reminder_time):
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute('''
            INSERT INTO reminders (user_id, channel_id, message, reminder_time)
            VALUES (?, ?, ?, ?)
        ''', (user_id, channel_id, message, reminder_time))

def get_reminders_due(time):
    with sqlite3.connect(DB_FILE) as conn:
        return conn.execute('''
            SELECT reminder_id, user_id, channel_id, message
            FROM reminders
            WHERE reminder_time <= ?
        ''', (time,)).fetchall()

def delete_reminder(reminder_id):
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute('''
            DELETE FROM reminders
            WHERE reminder_id = ?
        ''', (reminder_id,))

def get_all_reminders():
    with sqlite3.connect(DB_FILE) as conn:
        return conn.execute('''
            SELECT reminder_id, user_id, channel_id, message, reminder_time
            FROM reminders
        ''').fetchall()

def get_user_reminders(user_id):
    with sqlite3.connect(DB_FILE) as conn:
        return conn.execute('''
            SELECT reminder_id, channel_id, message, reminder_time
            FROM reminders
            WHERE user_id = ?
        ''', (user_id,)).fetchall()

def get_channel_reminders(channel_id):
    with sqlite3.connect(DB_FILE) as conn:
        return conn.execute('''
            SELECT reminder_id, user_id, message, reminder_time
            FROM reminders
            WHERE channel_id = ?
        ''', (channel_id,)).fetchall()

def check_dib(channel_id):
    with sqlite3.connect(DB_FILE) as conn:
        return conn.execute('''
            SELECT reminder_id, user_id, message, reminder_time
            FROM reminders
            WHERE channel_id = ? AND message = 'dib'
        ''', (channel_id,)).fetchall()

def get_all_dibs():
    with sqlite3.connect(DB_FILE) as conn:
        return conn.execute('''
            SELECT user_id, channel_id, reminder_time
            FROM reminders
            WHERE message = 'dib'
        ''').fetchall()

    
if __name__ == "__main__":
    init_db()
    print(get_reminders_due(999999999999))  # Example usage
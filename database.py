import sqlite3

DB_NAME = "project_data.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # ---------------- CHAT HISTORY TABLE ----------------
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            sender TEXT NOT NULL,          -- 'user' or 'bot'
            message TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # ---------------- SETTINGS TABLE ----------------
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            wa_id TEXT,
            wa_token TEXT,
            store_type TEXT,
            store_url TEXT,
            store_key TEXT,
            saved_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()
    print("✅ Database & Tables Ready!")


# ---------------- SAVE SETTINGS ----------------
def save_settings_to_db(wa_id, wa_token, store_type, store_url, store_key):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Optional: Delete old settings (only 1 active config)
    cursor.execute("DELETE FROM settings")

    cursor.execute('''
        INSERT INTO settings (wa_id, wa_token, store_type, store_url, store_key)
        VALUES (?, ?, ?, ?, ?)
    ''', (wa_id, wa_token, store_type, store_url, store_key))

    conn.commit()
    conn.close()
    print("✅ Settings saved in DB")


# ---------------- SAVE CHAT ----------------
def save_chat(user_id, sender, message):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO chat_history (user_id, sender, message)
        VALUES (?, ?, ?)
    ''', (user_id, sender, message))

    conn.commit()
    conn.close()
    print("📝 Chat saved in DB")


# ---------------- GET CHAT HISTORY ----------------
def get_chat_history():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM chat_history ORDER BY timestamp DESC")
    data = cursor.fetchall()

    conn.close()
    return data


if __name__ == "__main__":
    init_db()

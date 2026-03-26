import sqlite3
import os

DB_NAME = "wahoo.db"

def migrate():
    if os.path.exists(DB_NAME):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Create Payments Table if not exists
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER,
                amount REAL,
                date DATE,
                method TEXT,
                note TEXT,
                FOREIGN KEY (invoice_id) REFERENCES invoices (id)
            )
        ''')
        
        # Update settings for TVA if not already there
        cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('company_name', 'Gestion Auto Pro')")
        cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('tva_rate', '20')")
        
        conn.commit()
        conn.close()
        print("Migration successful: Payments table created/verified.")
    else:
        print("Database not found, init_db will handle creation.")

if __name__ == "__main__":
    migrate()

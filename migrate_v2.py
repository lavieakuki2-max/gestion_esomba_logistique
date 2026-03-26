import sqlite3
import os

DB_NAME = "wahoo.db"

def migrate():
    if os.path.exists(DB_NAME):
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        print("Starting migration...")
        
        # 1. Update Vehicles
        try:
            cursor.execute("ALTER TABLE vehicles ADD COLUMN price_km REAL DEFAULT 0")
            cursor.execute("ALTER TABLE vehicles ADD COLUMN price_driver REAL DEFAULT 0")
            print("Vehicles table updated.")
        except sqlite3.OperationalError:
            print("Vehicles columns already exist.")

        # 2. Update Clients
        try:
            cursor.execute("ALTER TABLE clients ADD COLUMN first_name TEXT")
            cursor.execute("ALTER TABLE clients ADD COLUMN license_num TEXT")
            cursor.execute("ALTER TABLE clients ADD COLUMN license_expiry DATE")
            print("Clients table updated.")
        except sqlite3.OperationalError:
            print("Clients columns already exist.")

        # 3. Update Rentals
        try:
            cursor.execute("ALTER TABLE rentals ADD COLUMN with_driver INTEGER DEFAULT 0")
            cursor.execute("ALTER TABLE rentals ADD COLUMN duration_days INTEGER")
            print("Rentals table updated.")
        except sqlite3.OperationalError:
            print("Rentals columns already exist.")

        # 4. Create Expenses Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                date DATE,
                category TEXT
            )
        ''')
        print("Expenses table verified/created.")
        
        conn.commit()
        conn.close()
        print("Migration completed successfully.")
    else:
        print("Database not found. Initializing fresh database.")
        from database import init_db
        init_db()

if __name__ == "__main__":
    migrate()

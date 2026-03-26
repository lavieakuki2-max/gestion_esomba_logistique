import sqlite3
import os

DB_NAME = "wahoo.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
# Vehicles Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT NOT NULL,
            model TEXT NOT NULL,
            year INTEGER,
            energy TEXT,
            mileage INTEGER,
            gearbox TEXT,
            registration TEXT,
            insurance_expiry DATE,
            maintenance_due DATE,
            category TEXT,
            status TEXT DEFAULT 'Disponible',
            price_buy REAL,
            price_sell REAL, -- Daily Price for rentals
            price_km REAL DEFAULT 0, -- NEW: Price per KM
            price_driver REAL DEFAULT 0, -- NEW: Driver price per day
            image_path TEXT,
            last_tech_check DATE
        )
    ''')

    # Clients Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, -- Full Name or Last Name
            first_name TEXT, -- NEW
            email TEXT,
            phone TEXT,
            address TEXT,
            license_num TEXT, -- NEW
            license_expiry DATE, -- NEW
            history TEXT
        )
    ''')

    # Sales Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id INTEGER,
            client_id INTEGER,
            date DATE,
            price REAL,
            warranty_months INTEGER,
            FOREIGN KEY (vehicle_id) REFERENCES vehicles (id),
            FOREIGN KEY (client_id) REFERENCES clients (id)
        )
    ''')

    # Rentals Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rentals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id INTEGER,
            client_id INTEGER,
            start_date DATE,
            end_date DATE,
            total_price REAL,
            deposit REAL,
            start_mileage INTEGER,
            end_mileage INTEGER,
            with_driver INTEGER DEFAULT 0, -- NEW: Boolean (0 or 1)
            duration_days INTEGER, -- NEW
            status TEXT,
            payment_status TEXT DEFAULT 'En attente',
            FOREIGN KEY (vehicle_id) REFERENCES vehicles (id),
            FOREIGN KEY (client_id) REFERENCES clients (id)
        )
    ''')

    # Invoices Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            date DATE,
            amount REAL,
            type TEXT, -- 'Sale' or 'Rental'
            reference_id INTEGER, -- Sale ID or Rental ID
            filepath TEXT,
            status TEXT DEFAULT 'Unpaid'
        )
    ''')

    # Settings Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')

    # Payments Table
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

    # Expenses Table [NEW]
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            date DATE,
            category TEXT
        )
    ''')
    
    # Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'User'
        )
    ''')
    
    # Insert default admin if table is empty
    cursor.execute("SELECT COUNT(*) as count FROM users")
    if cursor.fetchone()['count'] == 0:
        import hashlib
        admin_pwd = hashlib.sha256("admin".encode()).hexdigest()
        cursor.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", ("admin", admin_pwd, "Admin"))

    # Insert default settings
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('company_name', 'Gestion Auto Pro')")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('tva_rate', '20')")

    conn.commit()
    conn.close()
    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()

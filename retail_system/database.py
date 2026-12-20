import sqlite3

DB_NAME = "retail.db"

def get_connection():
    # timeout=10 ઉમેરવાથી 'database is locked' એરર આવતી નથી
    return sqlite3.connect(DB_NAME, timeout=10)

def init_db():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # પ્રોડક્ટ્સ ટેબલ
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL
            )
        """)

        # ગ્રાહકો (Customers) ટેબલ
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT UNIQUE NOT NULL
            )
        """)

        # વેચાણ (Sales) ટેબલ
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_no TEXT NOT NULL,
                customer_id INTEGER,
                product_id INTEGER,
                quantity INTEGER NOT NULL,
                total_price REAL NOT NULL,
                sale_date TEXT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
        """)

        conn.commit()
    except sqlite3.Error as e:
        print(f"[Database Error] ટેબલ બનાવવામાં સમસ્યા આવી: {e}")
    finally:
        if conn:
            conn.close()
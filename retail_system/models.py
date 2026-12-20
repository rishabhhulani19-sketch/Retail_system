import sqlite3
from datetime import datetime
from database import get_connection


class Product:
    def __init__(self, name, price, stock, product_id=None):
        if price < 0 or stock < 0:
            raise ValueError("કિંમત (Price) અને સ્ટોક (Stock) 0 કે તેથી વધુ હોવા જોઈએ.")
        self.product_id = product_id
        self.name = name.strip()
        self.price = float(price)
        self.stock = int(stock)

    def save(self):
        try:
            conn: sqlite3.Connection = get_connection()
            try:
                cursor = conn.cursor()
                # જો પ્રોડક્ટ પહેલેથી હોય તો સ્ટોક અને કિંમત અપડેટ કરો
                cursor.execute("SELECT product_id, stock FROM products WHERE name = ?", (self.name,))
                existing = cursor.fetchone()
                if existing:
                    self.product_id = existing[0]
                    new_stock = existing[1] + self.stock
                    cursor.execute(
                        "UPDATE products SET price = ?, stock = ? WHERE product_id = ?",
                        (self.price, new_stock, self.product_id)
                    )
                    self.stock = new_stock
                else:
                    cursor.execute(
                        "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
                        (self.name, self.price, self.stock)
                    )
                    self.product_id = cursor.lastrowid
                conn.commit()
            finally:
                conn.close()
        except sqlite3.Error as e:
            print(f"[Database Error] પ્રોડક્ટ સેવ કરવામાં એરર: {e}")

    @staticmethod
    def get_all():
        try:
            conn: sqlite3.Connection = get_connection()
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT product_id, name, price, stock FROM products")
                rows = cursor.fetchall()
                return [Product(name=r[1], price=r[2], stock=r[3], product_id=r[0]) for r in rows]
            finally:
                conn.close()
        except sqlite3.Error as e:
            print(f"[Database Error] પ્રોડક્ટ્સ લોડ કરવામાં એરર: {e}")
            return []

    @staticmethod
    def get_by_id(product_id):
        try:
            conn: sqlite3.Connection = get_connection()
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT product_id, name, price, stock FROM products WHERE product_id = ?", (product_id,))
                r = cursor.fetchone()
                if r:
                    return Product(name=r[1], price=r[2], stock=r[3], product_id=r[0])
                return None
            finally:
                conn.close()
        except sqlite3.Error as e:
            print(f"[Database Error] પ્રોડક્ટ શોધવામાં એરર: {e}")
            return None


class Customer:
    def __init__(self, name, phone, customer_id=None):
        if not name.strip() or not phone.strip():
            raise ValueError("ગ્રાહકનું નામ અને ફોન નંબર ખાલી ન હોઈ શકે.")
        self.customer_id = customer_id
        self.name = name.strip()
        self.phone = phone.strip()

    def save(self):
        try:
            conn: sqlite3.Connection = get_connection()
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT customer_id FROM customers WHERE phone = ?", (self.phone,))
                row = cursor.fetchone()
                if row:
                    self.customer_id = row[0]
                else:
                    cursor.execute(
                        "INSERT INTO customers (name, phone) VALUES (?, ?)",
                        (self.name, self.phone)
                    )
                    self.customer_id = cursor.lastrowid
                    conn.commit()
            finally:
                conn.close()
        except sqlite3.Error as e:
            print(f"[Database Error] ગ્રાહક સેવ કરવામાં એરર: {e}")


class Invoice:
    def __init__(self, customer):
        self.invoice_no = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.customer = customer
        self.items =  [] # (Product, quantity)
        self.date = datetime.now().strftime("%Y-%m-%d")

    def add_item(self, product, quantity):
        if quantity <= 0:
            raise ValueError("જથ્થો (Quantity) 1 કે તેથી વધુ હોવો જોઈએ.")
        if product.stock < quantity:
            raise ValueError(f"'{product.name}' નો પૂરતો સ્ટોક નથી (ઉપલબ્ધ સ્ટોક: {product.stock}).")
        self.items.append((product, quantity))

    def calculate_total(self):
        return sum(product.price * qty for product, qty in self.items)

    def finalize_sale(self):
        if not self.items:
            raise ValueError("બિલમાં ઓછામાં ઓછી એક પ્રોડક્ટ ઉમેરવી જરૂરી છે.")

        try:
            conn: sqlite3.Connection = get_connection()
            try:
                with conn:
                    cursor = conn.cursor()
                    for product, qty in self.items:
                        cursor.execute(
                            "UPDATE products SET stock = stock - ? WHERE product_id = ? AND stock >= ?",
                            (qty, product.product_id, qty)
                        )
                        if cursor.rowcount == 0:
                            raise ValueError(f"'{product.name}' માટે પૂરતો સ્ટોક ઉપલબ્ધ નથી.")

                        line_total = product.price * qty
                        cursor.execute("""
                            INSERT INTO sales (invoice_no, customer_id, product_id, quantity, total_price, sale_date)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (self.invoice_no, self.customer.customer_id, product.product_id, qty, line_total, self.date))
                return True
            finally:
                conn.close()
        except (ValueError, sqlite3.Error) as e:
            print(f"[Billing Error] વેચાણ પૂર્ણ થઈ શક્યું નથી: {e}")
            return False
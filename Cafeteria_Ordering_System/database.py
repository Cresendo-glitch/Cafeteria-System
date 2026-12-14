"""
database.py  -  DATABASE MODULE (SQLite)
Every SQL query of the system lives in this one class.
"""
import sqlite3

from models import MenuItem, make_user
from password import PasswordManager

VENDOR_KEY = "VENDOR2026"     # secret key needed to register as a vendor


class Database:
    def __init__(self, path="cafeteria.db"):
        self.__conn = sqlite3.connect(path)          # private connection
        self.__conn.row_factory = sqlite3.Row
        self.__create_tables()
        self.__add_demo_data()

    def __create_tables(self):
        self.__conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL,
                stall_name TEXT);
            CREATE TABLE IF NOT EXISTS menu_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                vendor_id INTEGER NOT NULL,
                total REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                created_at TEXT DEFAULT (datetime('now', 'localtime')));
            CREATE TABLE IF NOT EXISTS order_items (
                order_id INTEGER NOT NULL,
                item_id INTEGER NOT NULL,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL);
        """)

    def __add_demo_data(self):
        if self.__conn.execute("SELECT 1 FROM users").fetchone():
            return
        self.register("client1", "Juan Dela Cruz", "Client123", "client")
        self.register("vendor1", "Maria Santos", "Vendor123", "vendor", "Lola's Kitchen", VENDOR_KEY)
        self.register("vendor2", "Paolo Reyes", "Vendor123", "vendor", "Brew & Bites", VENDOR_KEY)
        for vendor_id, name, price, stock in [
                (2, "Chicken Adobo with Rice", 85, 30), (2, "Pork Sinigang with Rice", 95, 20),
                (2, "Halo-Halo", 65, 15), (3, "Iced Coffee", 55, 40),
                (3, "Ham & Cheese Sandwich", 60, 20), (3, "Cheesy Fries", 50, 25)]:
            self.__conn.execute("INSERT INTO menu_items (vendor_id, name, price, stock) VALUES (?,?,?,?)",
                                (vendor_id, name, price, stock))
        self.__conn.commit()

    # ===================== USERS =====================
    def register(self, username, full_name, password, role, stall_name=None, vendor_key=None):
        """Returns an error message, or None if successful."""
        username = username.strip().lower()
        if not username or not full_name.strip():
            return "Please fill in all fields."
        if role == "vendor":
            if vendor_key != VENDOR_KEY:
                return "Wrong vendor key."
            if not stall_name or not stall_name.strip():
                return "Stall name is required."
        error = PasswordManager.check_strength(password)
        if error:
            return error
        if self.__conn.execute("SELECT 1 FROM users WHERE username=?", (username,)).fetchone():
            return "Username already taken."
        pw_hash, salt = PasswordManager.hash_password(password)
        self.__conn.execute(
            "INSERT INTO users (username, password_hash, salt, full_name, role, stall_name) VALUES (?,?,?,?,?,?)",
            (username, pw_hash, salt, full_name.strip(), role, stall_name))
        self.__conn.commit()
        return None

    def login(self, username, password, role):
        """Returns a Client/Vendor object, or None if login failed."""
        row = self.__conn.execute("SELECT * FROM users WHERE username=? AND role=?",
                                  (username.strip().lower(), role)).fetchone()
        if row is None:
            return None
        user = make_user(row)
        return user if user.check_password(password) else None

    # ===================== MENU =====================
    def get_menu(self, vendor_id=None):
        sql = "SELECT m.*, u.stall_name FROM menu_items m JOIN users u ON u.id = m.vendor_id"
        if vendor_id:
            rows = self.__conn.execute(sql + " WHERE m.vendor_id=?", (vendor_id,)).fetchall()
        else:
            rows = self.__conn.execute(sql + " WHERE m.stock > 0").fetchall()
        return [MenuItem(r["id"], r["vendor_id"], r["name"], r["price"], r["stock"], r["stall_name"])
                for r in rows]

    def add_item(self, vendor, name, price, stock):
        item = MenuItem(None, vendor.user_id, name, price, stock)     # validates values
        self.__conn.execute("INSERT INTO menu_items (vendor_id, name, price, stock) VALUES (?,?,?,?)",
                            (vendor.user_id, item.name, item.price, item.stock))
        self.__conn.commit()

    def update_item(self, vendor, item_id, name, price, stock):
        item = MenuItem(item_id, vendor.user_id, name, price, stock)
        self.__conn.execute("UPDATE menu_items SET name=?, price=?, stock=? WHERE id=? AND vendor_id=?",
                            (item.name, item.price, item.stock, item_id, vendor.user_id))
        self.__conn.commit()

    def delete_item(self, vendor, item_id):
        self.__conn.execute("DELETE FROM menu_items WHERE id=? AND vendor_id=?", (item_id, vendor.user_id))
        self.__conn.commit()

    # ===================== ORDERS =====================
    def place_order(self, client):
        """Saves the client's cart as orders (one per vendor). Returns the order numbers."""
        cart = client.get_cart()
        if not cart:
            raise ValueError("Your cart is empty.")
        by_vendor = {}
        for item, qty in cart:
            by_vendor.setdefault(item.vendor_id, []).append((item, qty))
        order_ids = []
        try:
            for vendor_id, lines in by_vendor.items():
                total = sum(item.price * qty for item, qty in lines)
                cur = self.__conn.execute("INSERT INTO orders (client_id, vendor_id, total) VALUES (?,?,?)",
                                          (client.user_id, vendor_id, total))
                order_ids.append(cur.lastrowid)
                for item, qty in lines:
                    stock = self.__conn.execute("SELECT stock FROM menu_items WHERE id=?",
                                                (item.item_id,)).fetchone()
                    if stock is None or stock["stock"] < qty:
                        raise ValueError(f"Not enough stock for '{item.name}'.")
                    self.__conn.execute("UPDATE menu_items SET stock = stock - ? WHERE id=?", (qty, item.item_id))
                    self.__conn.execute("INSERT INTO order_items VALUES (?,?,?,?,?)",
                                        (cur.lastrowid, item.item_id, item.name, qty, item.price))
            self.__conn.commit()
        except Exception:
            self.__conn.rollback()        # undo everything if something failed
            raise
        client.clear_cart()
        return order_ids

    def get_orders(self, user):
        """POLYMORPHISM: works for a Client or a Vendor."""
        column = "client_id" if user.get_role() == "client" else "vendor_id"
        rows = self.__conn.execute(f"""
            SELECT o.*, c.full_name AS client_name, v.stall_name,
                   (SELECT GROUP_CONCAT(quantity || 'x ' || item_name, ', ')
                    FROM order_items WHERE order_id = o.id) AS items
            FROM orders o JOIN users c ON c.id = o.client_id JOIN users v ON v.id = o.vendor_id
            WHERE o.{column} = ? ORDER BY o.id DESC""", (user.user_id,)).fetchall()
        return [dict(r) for r in rows]

    def update_status(self, order_id, status):
        if status == "Cancelled":           # put the items back in stock
            for line in self.__conn.execute("SELECT * FROM order_items WHERE order_id=?", (order_id,)).fetchall():
                self.__conn.execute("UPDATE menu_items SET stock = stock + ? WHERE id=?",
                                    (line["quantity"], line["item_id"]))
        self.__conn.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
        self.__conn.commit()

    def close(self):
        self.__conn.close()

# modules/database.py
import os
import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_path):
        self.db_path = db_path
        # Create directory if it doesn't exist
        db_dir = os.path.dirname(db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
        self.init_database()
    
    def init_database(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            # ... rest of your initialization code
        except Exception as e:
            print(f"Database initialization error: {e}")
            raise
        
        # Products/Inventory Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                sku TEXT UNIQUE,
                cost_price REAL NOT NULL,
                selling_price REAL NOT NULL,
                quantity INTEGER DEFAULT 0,
                min_stock_level INTEGER DEFAULT 0,
                category TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Suppliers Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS suppliers (
                supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact_person TEXT,
                email TEXT,
                phone TEXT,
                address TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Customers Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                address TEXT,
                tax_id TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Purchases Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS purchases (
                purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_id INTEGER,
                purchase_date DATE NOT NULL,
                total_amount REAL NOT NULL,
                status TEXT DEFAULT 'pending',
                reference_number TEXT,
                FOREIGN KEY (supplier_id) REFERENCES suppliers (supplier_id)
            )
        ''')
        
        # Purchase Items Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS purchase_items (
                purchase_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                purchase_id INTEGER,
                product_id INTEGER,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total_price REAL NOT NULL,
                FOREIGN KEY (purchase_id) REFERENCES purchases (purchase_id),
                FOREIGN KEY (product_id) REFERENCES products (product_id)
            )
        ''')
        
        # Sales Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales (
                sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                sale_date DATE NOT NULL,
                total_amount REAL NOT NULL,
                status TEXT DEFAULT 'completed',
                FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
            )
        ''')
        
        # Sale Items Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sale_items (
                sale_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER,
                product_id INTEGER,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total_price REAL NOT NULL,
                FOREIGN KEY (sale_id) REFERENCES sales (sale_id),
                FOREIGN KEY (product_id) REFERENCES products (product_id)
            )
        ''')
        
        # Invoices Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS invoices (
                invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER,
                invoice_number TEXT UNIQUE NOT NULL,
                invoice_date DATE NOT NULL,
                due_date DATE,
                total_amount REAL NOT NULL,
                tax_amount REAL DEFAULT 0,
                status TEXT DEFAULT 'unpaid',
                FOREIGN KEY (sale_id) REFERENCES sales (sale_id)
            )
        ''')
        
        # Receipts Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS receipts (
                receipt_id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER,
                receipt_number TEXT UNIQUE NOT NULL,
                receipt_date DATE NOT NULL,
                amount_paid REAL NOT NULL,
                payment_method TEXT,
                FOREIGN KEY (invoice_id) REFERENCES invoices (invoice_id)
            )
        ''')
        
        # Estimates Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS estimates (
                estimate_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                estimate_number TEXT UNIQUE NOT NULL,
                estimate_date DATE NOT NULL,
                expiry_date DATE,
                total_amount REAL NOT NULL,
                status TEXT DEFAULT 'draft',
                FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
            )
        ''')
        
        # Estimate Items Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS estimate_items (
                estimate_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                estimate_id INTEGER,
                product_id INTEGER,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total_price REAL NOT NULL,
                FOREIGN KEY (estimate_id) REFERENCES estimates (estimate_id),
                FOREIGN KEY (product_id) REFERENCES products (product_id)
            )
        ''')
        
        conn.commit()
        conn.close()
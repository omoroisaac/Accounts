# modules/inventory.py
import sqlite3
from datetime import datetime

class Inventory:
    def __init__(self, db_path):
        self.db_path = db_path
    
    def add_product(self, name, description, sku, cost_price, selling_price, quantity=0, min_stock_level=0, category=""):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO products (name, description, sku, cost_price, selling_price, quantity, min_stock_level, category)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (name, description, sku, cost_price, selling_price, quantity, min_stock_level, category))
            
            conn.commit()
            product_id = cursor.lastrowid
            print(f"Product added successfully! Product ID: {product_id}")
            return product_id
        except sqlite3.IntegrityError:
            print("Error: SKU already exists!")
            return None
        finally:
            conn.close()
    
    def update_stock(self, product_id, quantity_change, action="add"):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT quantity FROM products WHERE product_id = ?', (product_id,))
        result = cursor.fetchone()
        
        if result:
            current_quantity = result[0]
            if action == "add":
                new_quantity = current_quantity + quantity_change
            elif action == "subtract":
                new_quantity = current_quantity - quantity_change
            else:
                new_quantity = quantity_change
            
            cursor.execute('''
                UPDATE products SET quantity = ? WHERE product_id = ?
            ''', (new_quantity, product_id))
            
            conn.commit()
            print(f"Stock updated successfully! New quantity: {new_quantity}")
        else:
            print("Product not found!")
        
        conn.close()
    
    def get_low_stock_items(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT product_id, name, quantity, min_stock_level 
            FROM products 
            WHERE quantity <= min_stock_level
        ''')
        
        low_stock_items = cursor.fetchall()
        conn.close()
        return low_stock_items
    
    def get_all_products(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM products')
        products = cursor.fetchall()
        conn.close()
        return products
# modules/purchases.py
import sqlite3
from datetime import datetime

class Purchases:
    def __init__(self, db_path):
        self.db_path = db_path
    
    def add_supplier(self, name, contact_person, email, phone, address):
        """Add a new supplier to the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO suppliers (name, contact_person, email, phone, address)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, contact_person, email, phone, address))
            
            supplier_id = cursor.lastrowid
            conn.commit()
            print(f"✅ Supplier added successfully! Supplier ID: {supplier_id}")
            return supplier_id
        except Exception as e:
            print(f"❌ Error adding supplier: {e}")
            return None
        finally:
            conn.close()
    
    def create_purchase(self, supplier_id, items, reference_number=None):
        """Create a new purchase order"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Calculate total amount
            total_amount = sum(item['quantity'] * item['unit_price'] for item in items)
            
            # Create purchase record
            cursor.execute('''
                INSERT INTO purchases (supplier_id, purchase_date, total_amount, reference_number, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (supplier_id, datetime.now().date(), total_amount, reference_number, 'received'))
            
            purchase_id = cursor.lastrowid
            
            # Add purchase items and update inventory
            for item in items:
                cursor.execute('''
                    INSERT INTO purchase_items (purchase_id, product_id, quantity, unit_price, total_price)
                    VALUES (?, ?, ?, ?, ?)
                ''', (purchase_id, item['product_id'], item['quantity'], item['unit_price'], 
                      item['quantity'] * item['unit_price']))
                
                # Update inventory - increase stock
                cursor.execute('''
                    UPDATE products SET quantity = quantity + ? WHERE product_id = ?
                ''', (item['quantity'], item['product_id']))
            
            conn.commit()
            print(f"✅ Purchase order created successfully! Purchase ID: {purchase_id}")
            return purchase_id
        except Exception as e:
            conn.rollback()
            print(f"❌ Error creating purchase: {e}")
            return None
        finally:
            conn.close()
    
    def get_suppliers(self):
        """Get all suppliers"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM suppliers ORDER BY name')
        suppliers = cursor.fetchall()
        conn.close()
        return suppliers
    
    def get_purchases(self, supplier_id=None):
        """Get all purchases, optionally filtered by supplier"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if supplier_id:
            cursor.execute('''
                SELECT p.*, s.name as supplier_name 
                FROM purchases p 
                JOIN suppliers s ON p.supplier_id = s.supplier_id 
                WHERE p.supplier_id = ?
                ORDER BY p.purchase_date DESC
            ''', (supplier_id,))
        else:
            cursor.execute('''
                SELECT p.*, s.name as supplier_name 
                FROM purchases p 
                JOIN suppliers s ON p.supplier_id = s.supplier_id 
                ORDER BY p.purchase_date DESC
            ''')
        
        purchases = cursor.fetchall()
        conn.close()
        return purchases

    def get_purchase_items(self, purchase_id):
        """Get items for a specific purchase"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT pi.*, p.name as product_name
            FROM purchase_items pi
            JOIN products p ON pi.product_id = p.product_id
            WHERE pi.purchase_id = ?
        ''', (purchase_id,))
        
        items = cursor.fetchall()
        conn.close()
        return items
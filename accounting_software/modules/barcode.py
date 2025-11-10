# modules/barcode.py
import sqlite3
import random
import string

class BarcodeSystem:
    def __init__(self, db_path):
        self.db_path = db_path
        self.init_barcode_support()
    
    def init_barcode_support(self):
        """Initialize barcode support in database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if barcode column exists in products table
        cursor.execute("PRAGMA table_info(products)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'barcode' not in columns:
            print("Adding barcode support to products table...")
            cursor.execute('ALTER TABLE products ADD COLUMN barcode TEXT')
        
        conn.commit()
        conn.close()
    
    def generate_barcode(self, product_id, product_name):
        """Generate a unique barcode for a product"""
        # In a real system, you might use: EAN-13, UPC, or other standards
        # For simplicity, we'll generate a custom format: PREFIX + PRODUCT_ID + RANDOM
        
        prefix = "ACCT"
        random_part = ''.join(random.choices(string.digits, k=6))
        barcode = f"{prefix}{product_id:06d}{random_part}"
        
        return barcode
    
    def assign_barcode_to_product(self, product_id):
        """Assign a barcode to a product"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get product details
        cursor.execute('SELECT name FROM products WHERE product_id = ?', (product_id,))
        product = cursor.fetchone()
        
        if not product:
            print("❌ Product not found!")
            return None
        
        product_name = product[0]
        barcode = self.generate_barcode(product_id, product_name)
        
        # Update product with barcode
        cursor.execute('UPDATE products SET barcode = ? WHERE product_id = ?', (barcode, product_id))
        conn.commit()
        conn.close()
        
        print(f"✅ Barcode assigned: {barcode}")
        return barcode
    
    def find_product_by_barcode(self, barcode):
        """Find product by barcode"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT product_id, name, description, selling_price, quantity 
            FROM products 
            WHERE barcode = ?
        ''', (barcode,))
        
        product = cursor.fetchone()
        conn.close()
        
        if product:
            return {
                'product_id': product[0],
                'name': product[1],
                'description': product[2],
                'price': product[3],
                'quantity': product[4]
            }
        else:
            return None
    
    def bulk_assign_barcodes(self):
        """Assign barcodes to all products without barcodes"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT product_id, name FROM products WHERE barcode IS NULL')
        products = cursor.fetchall()
        
        if not products:
            print("✅ All products already have barcodes!")
            return
        
        count = 0
        for product_id, product_name in products:
            barcode = self.generate_barcode(product_id, product_name)
            cursor.execute('UPDATE products SET barcode = ? WHERE product_id = ?', (barcode, product_id))
            count += 1
        
        conn.commit()
        conn.close()
        print(f"✅ Barcodes assigned to {count} products!")
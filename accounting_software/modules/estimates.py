# modules/estimates.py
import sqlite3
from datetime import datetime, timedelta

class Estimates:
    def __init__(self, db_path):
        self.db_path = db_path
    
    def create_estimate(self, customer_id, items, expiry_days=30, notes=""):
        """Create a new estimate/quotation"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Calculate total amount
            total_amount = sum(item['quantity'] * item['unit_price'] for item in items)
            
            # Generate estimate number
            cursor.execute("SELECT COALESCE(MAX(estimate_id), 0) + 1 FROM estimates")
            next_id = cursor.fetchone()[0]
            estimate_number = f"EST-{datetime.now().strftime('%Y%m%d')}-{next_id}"
            
            # Calculate expiry date
            expiry_date = (datetime.now() + timedelta(days=expiry_days)).date()
            
            # Create estimate record
            cursor.execute('''
                INSERT INTO estimates (customer_id, estimate_number, estimate_date, expiry_date, total_amount, status, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (customer_id, estimate_number, datetime.now().date(), expiry_date, total_amount, "draft", notes))
            
            estimate_id = cursor.lastrowid
            
            # Add estimate items
            for item in items:
                cursor.execute('''
                    INSERT INTO estimate_items (estimate_id, product_id, quantity, unit_price, total_price)
                    VALUES (?, ?, ?, ?, ?)
                ''', (estimate_id, item['product_id'], item['quantity'], item['unit_price'], 
                      item['quantity'] * item['unit_price']))
            
            conn.commit()
            print(f"✅ Estimate created successfully! Estimate Number: {estimate_number}")
            return estimate_id
        except Exception as e:
            conn.rollback()
            print(f"❌ Error creating estimate: {e}")
            return None
        finally:
            conn.close()
    
    def convert_estimate_to_sale(self, estimate_id):
        """Convert an estimate to an actual sale"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get estimate details and items
            cursor.execute('SELECT customer_id, total_amount FROM estimates WHERE estimate_id = ?', (estimate_id,))
            estimate = cursor.fetchone()
            
            if not estimate:
                print("❌ Estimate not found!")
                return None
            
            customer_id, total_amount = estimate
            
            cursor.execute('''
                SELECT product_id, quantity, unit_price 
                FROM estimate_items 
                WHERE estimate_id = ?
            ''', (estimate_id,))
            items_data = cursor.fetchall()
            
            # Convert to sale items format
            items = [{'product_id': item[0], 'quantity': item[1], 'unit_price': item[2]} for item in items_data]
            
            # Create sale
            from modules.sales import Sales
            sales = Sales(self.db_path)
            sale_id = sales.create_sale(customer_id, items)
            
            if sale_id:
                # Update estimate status
                cursor.execute('''
                    UPDATE estimates SET status = 'converted' WHERE estimate_id = ?
                ''', (estimate_id,))
                conn.commit()
                print(f"✅ Estimate converted to sale! Sale ID: {sale_id}")
                return sale_id
            else:
                return None
                
        except Exception as e:
            conn.rollback()
            print(f"❌ Error converting estimate: {e}")
            return None
        finally:
            conn.close()
    
    def get_estimate_details(self, estimate_id):
        """Get detailed estimate information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT e.*, c.name as customer_name, c.email, c.phone, c.address, c.tax_id
            FROM estimates e
            JOIN customers c ON e.customer_id = c.customer_id
            WHERE e.estimate_id = ?
        ''', (estimate_id,))
        
        estimate = cursor.fetchone()
        conn.close()
        return estimate
    
    def get_estimate_items(self, estimate_id):
        """Get items for a specific estimate"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT ei.*, p.name as product_name, p.description, p.sku
            FROM estimate_items ei
            JOIN products p ON ei.product_id = p.product_id
            WHERE ei.estimate_id = ?
        ''', (estimate_id,))
        
        items = cursor.fetchall()
        conn.close()
        return items
    
    def get_all_estimates(self, status=None, customer_id=None):
        """Get all estimates with optional filtering"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT e.*, c.name as customer_name
            FROM estimates e
            JOIN customers c ON e.customer_id = c.customer_id
            WHERE 1=1
        '''
        params = []
        
        if status:
            query += ' AND e.status = ?'
            params.append(status)
        
        if customer_id:
            query += ' AND e.customer_id = ?'
            params.append(customer_id)
        
        query += ' ORDER BY e.estimate_date DESC'
        
        cursor.execute(query, params)
        estimates = cursor.fetchall()
        conn.close()
        return estimates
    
    def update_estimate_status(self, estimate_id, status):
        """Update estimate status (draft, sent, accepted, rejected, converted)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE estimates SET status = ? WHERE estimate_id = ?
            ''', (status, estimate_id))
            
            if cursor.rowcount == 0:
                print("❌ Estimate not found!")
                return False
            
            conn.commit()
            print(f"✅ Estimate status updated to: {status}")
            return True
        except Exception as e:
            print(f"❌ Error updating estimate status: {e}")
            return False
        finally:
            conn.close()
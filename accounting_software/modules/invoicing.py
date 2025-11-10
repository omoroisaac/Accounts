# modules/invoicing.py
import sqlite3
from datetime import datetime, timedelta

class Invoicing:
    def __init__(self, db_path):
        self.db_path = db_path
    
    def generate_invoice(self, sale_id, due_days=30):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get sale details
            cursor.execute('''
                SELECT customer_id, total_amount FROM sales WHERE sale_id = ?
            ''', (sale_id,))
            sale = cursor.fetchone()
            
            if not sale:
                print("Sale not found!")
                return None
            
            customer_id, total_amount = sale
            
            # Generate invoice number
            invoice_number = f"INV-{datetime.now().strftime('%Y%m%d')}-{sale_id}"
            
            # Calculate due date
            due_date = (datetime.now() + timedelta(days=due_days)).date()
            
            # Create invoice
            cursor.execute('''
                INSERT INTO invoices (sale_id, invoice_number, invoice_date, due_date, total_amount)
                VALUES (?, ?, ?, ?, ?)
            ''', (sale_id, invoice_number, datetime.now().date(), due_date, total_amount))
            
            invoice_id = cursor.lastrowid
            conn.commit()
            
            print(f"Invoice generated successfully! Invoice Number: {invoice_number}")
            return invoice_id
        except Exception as e:
            conn.rollback()
            print(f"Error generating invoice: {e}")
            return None
        finally:
            conn.close()
    
    def get_invoice_details(self, invoice_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT i.*, c.name as customer_name, c.address, c.email, c.phone
            FROM invoices i
            JOIN sales s ON i.sale_id = s.sale_id
            JOIN customers c ON s.customer_id = c.customer_id
            WHERE i.invoice_id = ?
        ''', (invoice_id,))
        
        invoice = cursor.fetchone()
        conn.close()
        return invoice
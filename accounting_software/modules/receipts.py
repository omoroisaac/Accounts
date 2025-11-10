# modules/receipts.py
import sqlite3
from datetime import datetime

class Receipts:
    def __init__(self, db_path):
        self.db_path = db_path
    
    def generate_receipt(self, invoice_id, amount_paid, payment_method="Cash"):
        """Generate a receipt for invoice payment"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get invoice details
            cursor.execute('''
                SELECT invoice_id, total_amount, status, sale_id FROM invoices WHERE invoice_id = ?
            ''', (invoice_id,))
            invoice = cursor.fetchone()
            
            if not invoice:
                print("❌ Invoice not found!")
                return None
            
            inv_id, total_amount, status, sale_id = invoice
            
            # Check if invoice is already fully paid
            if status == 'paid':
                print("❌ Invoice is already fully paid!")
                return None
            
            # Calculate remaining amount
            cursor.execute('''
                SELECT COALESCE(SUM(amount_paid), 0) FROM receipts WHERE invoice_id = ?
            ''', (invoice_id,))
            total_paid = cursor.fetchone()[0]
            remaining_amount = total_amount - total_paid
            
            if amount_paid > remaining_amount:
                print(f"❌ Amount paid (${amount_paid}) exceeds remaining amount (${remaining_amount:.2f})!")
                return None
            
            # Generate receipt number
            receipt_number = f"RCP-{datetime.now().strftime('%Y%m%d')}-{invoice_id}"
            
            # Create receipt
            cursor.execute('''
                INSERT INTO receipts (invoice_id, receipt_number, receipt_date, amount_paid, payment_method)
                VALUES (?, ?, ?, ?, ?)
            ''', (invoice_id, receipt_number, datetime.now().date(), amount_paid, payment_method))
            
            receipt_id = cursor.lastrowid
            
            # Update invoice status
            new_status = "paid" if (total_paid + amount_paid) >= total_amount else "partially_paid"
            cursor.execute('''
                UPDATE invoices SET status = ? WHERE invoice_id = ?
            ''', (new_status, invoice_id))
            
            conn.commit()
            
            print(f"✅ Receipt generated successfully! Receipt Number: {receipt_number}")
            print(f"💰 Payment: ${amount_paid:.2f} via {payment_method}")
            print(f"📄 Invoice status: {new_status}")
            
            return receipt_id
        except Exception as e:
            conn.rollback()
            print(f"❌ Error generating receipt: {e}")
            return None
        finally:
            conn.close()
    
    def get_receipt_details(self, receipt_id):
        """Get detailed receipt information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT r.*, i.invoice_number, i.total_amount, c.name as customer_name
            FROM receipts r
            JOIN invoices i ON r.invoice_id = i.invoice_id
            JOIN sales s ON i.sale_id = s.sale_id
            JOIN customers c ON s.customer_id = c.customer_id
            WHERE r.receipt_id = ?
        ''', (receipt_id,))
        
        receipt = cursor.fetchone()
        conn.close()
        return receipt
    
    def get_receipts_by_invoice(self, invoice_id):
        """Get all receipts for a specific invoice"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM receipts WHERE invoice_id = ? ORDER BY receipt_date
        ''', (invoice_id,))
        
        receipts = cursor.fetchall()
        conn.close()
        return receipts

    def get_all_receipts(self, limit=50):
        """Get all receipts with pagination"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT r.*, i.invoice_number, c.name as customer_name
            FROM receipts r
            JOIN invoices i ON r.invoice_id = i.invoice_id
            JOIN sales s ON i.sale_id = s.sale_id
            JOIN customers c ON s.customer_id = c.customer_id
            ORDER BY r.receipt_date DESC
            LIMIT ?
        ''', (limit,))
        
        receipts = cursor.fetchall()
        conn.close()
        return receipts
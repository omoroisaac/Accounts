# modules/email_system.py
import sqlite3
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib
import os

class EmailSystem:
    def __init__(self, db_path):
        self.db_path = db_path
        self.smtp_server = None
        self.smtp_port = None
        self.email_address = None
        self.email_password = None
        self.load_email_settings()
    
    def load_email_settings(self):
        """Load email settings from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create email settings table if it doesn't exist
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS email_settings (
                setting_id INTEGER PRIMARY KEY AUTOINCREMENT,
                smtp_server TEXT,
                smtp_port INTEGER,
                email_address TEXT,
                email_password TEXT,
                is_configured INTEGER DEFAULT 0
            )
        ''')
        
        # Check if settings exist
        cursor.execute('SELECT * FROM email_settings WHERE is_configured = 1')
        settings = cursor.fetchone()
        
        if settings:
            self.smtp_server = settings[1]
            self.smtp_port = settings[2]
            self.email_address = settings[3]
            self.email_password = settings[4]
        
        conn.close()
    
    def configure_email(self, smtp_server, smtp_port, email_address, email_password):
        """Configure email settings"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Clear existing settings
            cursor.execute('DELETE FROM email_settings')
            
            # Insert new settings
            cursor.execute('''
                INSERT INTO email_settings (smtp_server, smtp_port, email_address, email_password, is_configured)
                VALUES (?, ?, ?, ?, 1)
            ''', (smtp_server, smtp_port, email_address, email_password))
            
            conn.commit()
            
            self.smtp_server = smtp_server
            self.smtp_port = smtp_port
            self.email_address = email_address
            self.email_password = email_password
            
            print("✅ Email configuration saved successfully!")
            return True
        except Exception as e:
            print(f"❌ Error configuring email: {e}")
            return False
        finally:
            conn.close()
    
    def send_invoice_email(self, invoice_id, recipient_email):
        """Send invoice via email"""
        if not self.is_configured():
            print("❌ Email system not configured!")
            return False
        
        # Get invoice details
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT i.invoice_number, i.total_amount, c.name
            FROM invoices i
            JOIN sales s ON i.sale_id = s.sale_id
            JOIN customers c ON s.customer_id = c.customer_id
            WHERE i.invoice_id = ?
        ''', (invoice_id,))
        
        invoice = cursor.fetchone()
        conn.close()
        
        if not invoice:
            print("❌ Invoice not found!")
            return False
        
        invoice_number, total_amount, customer_name = invoice
        
        try:
            # Create email message
            message = MimeMultipart()
            message["From"] = self.email_address
            message["To"] = recipient_email
            message["Subject"] = f"Invoice {invoice_number} - Accounting System"
            
            # Email body
            body = f"""
            Dear {customer_name},
            
            Please find your invoice attached.
            
            Invoice Number: {invoice_number}
            Total Amount: ${total_amount:,.2f}
            
            Thank you for your business!
            
            Best regards,
            Accounting System
            """
            
            message.attach(MimeText(body, "plain"))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_address, self.email_password)
                server.send_message(message)
            
            print(f"✅ Invoice email sent to {recipient_email}")
            return True
            
        except Exception as e:
            print(f"❌ Error sending email: {e}")
            return False
    
    def is_configured(self):
        """Check if email system is configured"""
        return all([self.smtp_server, self.smtp_port, self.email_address, self.email_password])
    
    def test_email_configuration(self):
        """Test email configuration"""
        if not self.is_configured():
            print("❌ Email system not configured!")
            return False
        
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_address, self.email_password)
            print("✅ Email configuration test passed!")
            return True
        except Exception as e:
            print(f"❌ Email configuration test failed: {e}")
            return False
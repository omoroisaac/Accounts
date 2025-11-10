# modules/tax.py
import sqlite3

class TaxSystem:
    def __init__(self, db_path):
        self.db_path = db_path
        self.init_tax_tables()
    
    def init_tax_tables(self):
        """Initialize tax-related tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tax rates table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tax_rates (
                tax_id INTEGER PRIMARY KEY AUTOINCREMENT,
                tax_name TEXT NOT NULL,
                tax_rate REAL NOT NULL,  -- percentage
                tax_type TEXT DEFAULT 'sales',  -- sales or purchase
                is_active INTEGER DEFAULT 1,
                description TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Add default tax rates if none exist
        cursor.execute("SELECT COUNT(*) FROM tax_rates")
        if cursor.fetchone()[0] == 0:
            default_taxes = [
                ('VAT', 16.0, 'sales', 'Value Added Tax'),
                ('Sales Tax', 8.0, 'sales', 'General Sales Tax'),
                ('Service Tax', 10.0, 'sales', 'Service Tax'),
                ('Zero Rate', 0.0, 'sales', 'Zero Rated Items')
            ]
            
            for tax in default_taxes:
                cursor.execute('''
                    INSERT INTO tax_rates (tax_name, tax_rate, tax_type, description)
                    VALUES (?, ?, ?, ?)
                ''', tax)
        
        conn.commit()
        conn.close()
    
    def calculate_tax(self, amount, tax_rate_id):
        """Calculate tax amount for a given amount and tax rate"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT tax_rate FROM tax_rates WHERE tax_id = ? AND is_active = 1', (tax_rate_id,))
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            return 0.0
        
        tax_rate = result[0]
        tax_amount = (amount * tax_rate) / 100
        return round(tax_amount, 2)
    
    def get_tax_rates(self, tax_type='sales'):
        """Get all tax rates for a specific type"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT tax_id, tax_name, tax_rate, description 
            FROM tax_rates 
            WHERE tax_type = ? AND is_active = 1
            ORDER BY tax_rate DESC
        ''', (tax_type,))
        
        tax_rates = cursor.fetchall()
        conn.close()
        return tax_rates
    
    def add_tax_rate(self, tax_name, tax_rate, tax_type='sales', description=''):
        """Add a new tax rate"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO tax_rates (tax_name, tax_rate, tax_type, description)
                VALUES (?, ?, ?, ?)
            ''', (tax_name, tax_rate, tax_type, description))
            
            tax_id = cursor.lastrowid
            conn.commit()
            print(f"✅ Tax rate '{tax_name}' added successfully!")
            return tax_id
        except Exception as e:
            print(f"❌ Error adding tax rate: {e}")
            return None
        finally:
            conn.close()
    
    def apply_tax_to_sale(self, sale_id, tax_rate_id):
        """Apply tax to a sale and update totals"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get sale total
            cursor.execute('SELECT total_amount FROM sales WHERE sale_id = ?', (sale_id,))
            sale = cursor.fetchone()
            
            if not sale:
                print("❌ Sale not found!")
                return False
            
            total_amount = sale[0]
            
            # Calculate tax
            tax_amount = self.calculate_tax(total_amount, tax_rate_id)
            
            # Update sale with tax
            cursor.execute('''
                UPDATE sales 
                SET total_amount = ?, tax_amount = ?, tax_rate_id = ?
                WHERE sale_id = ?
            ''', (total_amount + tax_amount, tax_amount, tax_rate_id, sale_id))
            
            conn.commit()
            print(f"✅ Tax applied to sale: ${tax_amount:.2f}")
            return True
        except Exception as e:
            print(f"❌ Error applying tax: {e}")
            return False
        finally:
            conn.close()
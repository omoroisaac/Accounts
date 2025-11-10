# modules/currency.py
import sqlite3
import requests
import json
from datetime import datetime

class CurrencySystem:
    def __init__(self, db_path):
        self.db_path = db_path
        self.base_currency = "USD"
        self.init_currency_tables()
    
    def init_currency_tables(self):
        """Initialize currency-related tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Currencies table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS currencies (
                currency_id INTEGER PRIMARY KEY AUTOINCREMENT,
                currency_code TEXT UNIQUE NOT NULL,
                currency_name TEXT NOT NULL,
                exchange_rate REAL DEFAULT 1.0,
                is_base INTEGER DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Add default currencies if none exist
        cursor.execute("SELECT COUNT(*) FROM currencies")
        if cursor.fetchone()[0] == 0:
            default_currencies = [
                ('USD', 'US Dollar', 1.0, 1),
                ('EUR', 'Euro', 0.85, 0),
                ('GBP', 'British Pound', 0.73, 0),
                ('CAD', 'Canadian Dollar', 1.25, 0),
                ('KES', 'Kenyan Shilling', 110.5, 0),
                ('NGN', 'Nigerian Naira', 410.0, 0),
                ('GHS', 'Ghanaian Cedi', 5.8, 0)
            ]
            
            for currency in default_currencies:
                cursor.execute('''
                    INSERT INTO currencies (currency_code, currency_name, exchange_rate, is_base)
                    VALUES (?, ?, ?, ?)
                ''', currency)
        
        conn.commit()
        conn.close()
    
    def update_exchange_rates(self):
        """Update exchange rates from API (simulated)"""
        print("🔄 Updating exchange rates...")
        
        # In a real application, you would use an API like:
        # https://api.exchangerate-api.com/v4/latest/USD
        # For now, we'll simulate updated rates
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Simulated updated rates (in a real app, fetch from API)
        updated_rates = {
            'EUR': 0.92,
            'GBP': 0.79,
            'CAD': 1.35,
            'KES': 115.2,
            'NGN': 420.5,
            'GHS': 6.1
        }
        
        for currency_code, rate in updated_rates.items():
            cursor.execute('''
                UPDATE currencies 
                SET exchange_rate = ?, last_updated = ?
                WHERE currency_code = ?
            ''', (rate, datetime.now(), currency_code))
        
        conn.commit()
        conn.close()
        print("✅ Exchange rates updated successfully!")
    
    def convert_amount(self, amount, from_currency, to_currency):
        """Convert amount from one currency to another"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get exchange rates
        cursor.execute('SELECT exchange_rate FROM currencies WHERE currency_code = ?', (from_currency,))
        from_rate = cursor.fetchone()
        
        cursor.execute('SELECT exchange_rate FROM currencies WHERE currency_code = ?', (to_currency,))
        to_rate = cursor.fetchone()
        
        conn.close()
        
        if not from_rate or not to_rate:
            print("❌ Currency not found!")
            return amount
        
        # Convert to base currency first, then to target currency
        amount_in_base = amount / from_rate[0]
        converted_amount = amount_in_base * to_rate[0]
        
        return round(converted_amount, 2)
    
    def get_currencies(self):
        """Get all available currencies"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT currency_code, currency_name, exchange_rate FROM currencies ORDER BY currency_code')
        currencies = cursor.fetchall()
        conn.close()
        
        return currencies
    
    def set_base_currency(self, currency_code):
        """Set the base currency for the system"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # First, reset all currencies to not base
            cursor.execute('UPDATE currencies SET is_base = 0')
            
            # Set the new base currency
            cursor.execute('UPDATE currencies SET is_base = 1 WHERE currency_code = ?', (currency_code,))
            
            if cursor.rowcount == 0:
                print("❌ Currency not found!")
                return False
            
            self.base_currency = currency_code
            conn.commit()
            print(f"✅ Base currency set to {currency_code}")
            return True
        except Exception as e:
            print(f"❌ Error setting base currency: {e}")
            return False
        finally:
            conn.close()
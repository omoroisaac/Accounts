# modules/security.py
import sqlite3
import hashlib
import getpass

class Security:
    def __init__(self, db_path):
        self.db_path = db_path
        self.init_security_tables()
    
    def init_security_tables(self):
        """Initialize security-related tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_log (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                table_name TEXT,
                record_id INTEGER,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        """Hash a password for storage"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_user(self, username, password, role="user"):
        """Create a new user account"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            password_hash = self.hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, password_hash, role)
                VALUES (?, ?, ?)
            ''', (username, password_hash, role))
            
            user_id = cursor.lastrowid
            conn.commit()
            print(f"User '{username}' created successfully!")
            return user_id
        except sqlite3.IntegrityError:
            print("Error: Username already exists!")
            return None
        finally:
            conn.close()
    
    def verify_user(self, username, password):
        """Verify user credentials"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT user_id, password_hash, role FROM users WHERE username = ?
        ''', (username,))
        
        user = cursor.fetchone()
        conn.close()
        
        if user and user[1] == self.hash_password(password):
            return {'user_id': user[0], 'username': username, 'role': user[2]}
        
        return None
    
    def log_audit_event(self, user_id, action, table_name=None, record_id=None, ip_address="localhost"):
        """Log an audit event"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO audit_log (user_id, action, table_name, record_id, ip_address)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, action, table_name, record_id, ip_address))
        
        conn.commit()
        conn.close()
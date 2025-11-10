# modules/security.py
import sqlite3
import hashlib
import getpass
from datetime import datetime

class Security:
    def __init__(self, db_path):
        self.db_path = db_path
        self.current_user = None
        self.init_security_tables()
    
    def init_security_tables(self):
        """Initialize security-related tables with proper error handling"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Users table - check if it exists and has the right structure
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    role TEXT DEFAULT 'user',
                    is_active INTEGER DEFAULT 1,
                    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP
                )
            ''')
            
            # Check if full_name column exists, if not add it
            cursor.execute("PRAGMA table_info(users)")
            columns = [column[1] for column in cursor.fetchall()]
            
            if 'full_name' not in columns:
                print("Adding missing 'full_name' column to users table...")
                cursor.execute('ALTER TABLE users ADD COLUMN full_name TEXT NOT NULL DEFAULT "System User"')
            
            if 'is_active' not in columns:
                print("Adding missing 'is_active' column to users table...")
                cursor.execute('ALTER TABLE users ADD COLUMN is_active INTEGER DEFAULT 1')
            
            if 'last_login' not in columns:
                print("Adding missing 'last_login' column to users table...")
                cursor.execute('ALTER TABLE users ADD COLUMN last_login TIMESTAMP')
            
            # Audit log table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_log (
                    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    username TEXT,
                    action TEXT NOT NULL,
                    table_name TEXT,
                    record_id INTEGER,
                    old_values TEXT,
                    new_values TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    ip_address TEXT DEFAULT 'localhost'
                )
            ''')
            
            # Create default admin user if no users exist
            cursor.execute("SELECT COUNT(*) FROM users")
            if cursor.fetchone()[0] == 0:
                self._create_default_admin(cursor)
            else:
                # Update existing admin user if needed
                cursor.execute("SELECT user_id FROM users WHERE username = 'admin'")
                admin_user = cursor.fetchone()
                if admin_user:
                    # Ensure admin has full_name
                    cursor.execute("UPDATE users SET full_name = 'System Administrator' WHERE username = 'admin' AND full_name IS NULL")
            
            conn.commit()
            print("Security tables initialized successfully!")
            
        except Exception as e:
            print(f"Error initializing security tables: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def _create_default_admin(self, cursor):
        """Create default admin user"""
        password_hash = self.hash_password("admin123")
        try:
            cursor.execute('''
                INSERT INTO users (username, password_hash, full_name, role)
                VALUES (?, ?, ?, ?)
            ''', ("admin", password_hash, "System Administrator", "admin"))
            print("Default admin user created: username='admin', password='admin123'")
        except sqlite3.IntegrityError:
            print("Admin user already exists")
    
    def hash_password(self, password):
        """Hash a password for storage"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password, password_hash):
        """Verify a password against its hash"""
        return self.hash_password(password) == password_hash
    
    def authenticate_user(self, username, password):
        """Authenticate a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT user_id, username, password_hash, full_name, role, is_active 
                FROM users WHERE username = ? AND is_active = 1
            ''', (username,))
            
            user_data = cursor.fetchone()
            
            if not user_data:
                print("❌ User not found or account inactive!")
                return None
            
            user_id, username, password_hash, full_name, role, is_active = user_data
            
            if not self.verify_password(password, password_hash):
                print("❌ Invalid password!")
                return None
            
            # Update last login
            cursor.execute('''
                UPDATE users SET last_login = ? WHERE user_id = ?
            ''', (datetime.now(), user_id))
            conn.commit()
            
            user_info = {
                'user_id': user_id,
                'username': username,
                'full_name': full_name,
                'role': role
            }
            
            # Log successful login
            self.log_audit_event(
                user_id=user_id,
                action="LOGIN_SUCCESS",
                table_name="users",
                record_id=user_id
            )
            
            print(f"✅ Welcome, {full_name}!")
            return user_info
            
        except Exception as e:
            print(f"❌ Authentication error: {e}")
            return None
        finally:
            conn.close()
    
    def create_user(self, username, password, full_name, role="user"):
        """Create a new user account"""
        if self.current_user and self.current_user['role'] != 'admin':
            print("❌ Error: Only administrators can create users!")
            return None
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            password_hash = self.hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, password_hash, full_name, role)
                VALUES (?, ?, ?, ?)
            ''', (username, password_hash, full_name, role))
            
            user_id = cursor.lastrowid
            conn.commit()
            
            # Log the action
            self.log_audit_event(
                user_id=self.current_user['user_id'] if self.current_user else None,
                action="USER_CREATED",
                table_name="users",
                record_id=user_id,
                new_values=f"username: {username}, role: {role}"
            )
            
            print(f"✅ User '{username}' created successfully!")
            return user_id
        except sqlite3.IntegrityError:
            print("❌ Error: Username already exists!")
            return None
        except Exception as e:
            print(f"❌ Error creating user: {e}")
            return None
        finally:
            conn.close()
    
    def log_audit_event(self, user_id, action, table_name=None, record_id=None, 
                       old_values=None, new_values=None, ip_address="localhost"):
        """Log an audit event"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get username if user_id is provided
            username = None
            if user_id:
                cursor.execute('SELECT username FROM users WHERE user_id = ?', (user_id,))
                result = cursor.fetchone()
                username = result[0] if result else None
            
            cursor.execute('''
                INSERT INTO audit_log (user_id, username, action, table_name, 
                                     record_id, old_values, new_values, ip_address)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, username, action, table_name, record_id, old_values, new_values, ip_address))
            
            conn.commit()
        except Exception as e:
            print(f"Error logging audit event: {e}")
        finally:
            conn.close()
    
    def get_audit_log(self, limit=50, user_id=None):
        """Get audit log entries"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            if user_id:
                cursor.execute('''
                    SELECT timestamp, username, action, table_name, record_id, old_values, new_values
                    FROM audit_log 
                    WHERE user_id = ?
                    ORDER BY timestamp DESC
                    LIMIT ?
                ''', (user_id, limit))
            else:
                cursor.execute('''
                    SELECT timestamp, username, action, table_name, record_id, old_values, new_values
                    FROM audit_log 
                    ORDER BY timestamp DESC
                    LIMIT ?
                ''', (limit,))
            
            logs = cursor.fetchall()
            return logs
        finally:
            conn.close()
    
    def list_users(self):
        """List all users (admin only)"""
        if self.current_user and self.current_user['role'] != 'admin':
            print("❌ Only administrators can view user list!")
            return []
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT user_id, username, full_name, role, is_active, created_date, last_login
                FROM users
                ORDER BY username
            ''')
            
            users = cursor.fetchall()
            return users
        finally:
            conn.close()
    
    def change_user_role(self, username, new_role):
        """Change user role (admin only)"""
        if self.current_user and self.current_user['role'] != 'admin':
            print("❌ Only administrators can change user roles!")
            return False
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE users SET role = ? WHERE username = ?
            ''', (new_role, username))
            
            if cursor.rowcount == 0:
                print(f"❌ User '{username}' not found!")
                return False
            
            conn.commit()
            
            # Log the action
            self.log_audit_event(
                user_id=self.current_user['user_id'],
                action="USER_ROLE_CHANGED",
                table_name="users",
                record_id=None,
                new_values=f"username: {username}, new_role: {new_role}"
            )
            
            print(f"✅ User '{username}' role changed to '{new_role}'")
            return True
        except Exception as e:
            print(f"❌ Error changing user role: {e}")
            return False
        finally:
            conn.close()
    
    def deactivate_user(self, username):
        """Deactivate a user account (admin only)"""
        if self.current_user and self.current_user['role'] != 'admin':
            print("❌ Only administrators can deactivate users!")
            return False
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE users SET is_active = 0 WHERE username = ?
            ''', (username,))
            
            if cursor.rowcount == 0:
                print(f"❌ User '{username}' not found!")
                return False
            
            conn.commit()
            
            # Log the action
            self.log_audit_event(
                user_id=self.current_user['user_id'],
                action="USER_DEACTIVATED",
                table_name="users",
                record_id=None,
                new_values=f"username: {username}"
            )
            
            print(f"✅ User '{username}' deactivated")
            return True
        except Exception as e:
            print(f"❌ Error deactivating user: {e}")
            return False
        finally:
            conn.close()
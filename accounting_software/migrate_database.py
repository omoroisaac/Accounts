# migrate_database.py
import sqlite3
import os

def migrate_database():
    """Migrate existing database to support security features"""
    db_path = "database/accounting.db"
    
    if not os.path.exists(db_path):
        print("Database file not found. Nothing to migrate.")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("🔧 Migrating database to support security features...")
    
    try:
        # Check if users table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        users_table_exists = cursor.fetchone() is not None
        
        if users_table_exists:
            # Check existing columns in users table
            cursor.execute("PRAGMA table_info(users)")
            columns = [column[1] for column in cursor.fetchall()]
            print(f"Existing users table columns: {columns}")
            
            # Add missing columns
            if 'full_name' not in columns:
                print("Adding 'full_name' column...")
                cursor.execute('ALTER TABLE users ADD COLUMN full_name TEXT NOT NULL DEFAULT "System User"')
            
            if 'is_active' not in columns:
                print("Adding 'is_active' column...")
                cursor.execute('ALTER TABLE users ADD COLUMN is_active INTEGER DEFAULT 1')
            
            if 'last_login' not in columns:
                print("Adding 'last_login' column...")
                cursor.execute('ALTER TABLE users ADD COLUMN last_login TIMESTAMP')
        
        # Create audit_log table if it doesn't exist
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
        
        # Ensure there's at least one admin user
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
        admin_exists = cursor.fetchone()[0] > 0
        
        if not admin_exists:
            print("Creating default admin user...")
            import hashlib
            password_hash = hashlib.sha256("admin123".encode()).hexdigest()
            cursor.execute('''
                INSERT INTO users (username, password_hash, full_name, role)
                VALUES (?, ?, ?, ?)
            ''', ("admin", password_hash, "System Administrator", "admin"))
            print("Default admin created: username='admin', password='admin123'")
        else:
            # Update existing admin if needed
            cursor.execute("UPDATE users SET role = 'admin' WHERE username = 'admin'")
            cursor.execute("UPDATE users SET full_name = 'System Administrator' WHERE username = 'admin' AND full_name IS NULL")
        
        conn.commit()
        print("✅ Database migration completed successfully!")
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()
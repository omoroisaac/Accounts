# modules/backup.py
import shutil
from datetime import datetime
import os

class BackupSystem:
    def __init__(self, db_path):
        self.db_path = db_path
        self.backup_dir = "backups"
        self.ensure_backup_dir()
    
    def ensure_backup_dir(self):
        """Create backup directory if it doesn't exist"""
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
    
    def create_backup(self):
        """Create a backup of the database"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"{self.backup_dir}/accounting_backup_{timestamp}.db"
        
        try:
            shutil.copy2(self.db_path, backup_file)
            print(f"✅ Backup created: {backup_file}")
            return backup_file
        except Exception as e:
            print(f"❌ Backup failed: {e}")
            return None
    
    def auto_backup(self):
        """Automatically create backup if it's been a while since last backup"""
        try:
            backups = self.list_backups()
            if not backups:
                print("🔄 No backups found. Creating first backup...")
                return self.create_backup()
            
            # Get the latest backup
            latest_backup = backups[0]
            latest_backup_time = latest_backup[1]
            
            # Calculate time difference
            time_diff = datetime.now() - latest_backup_time
            
            # Create backup if last backup was more than 24 hours ago
            if time_diff.total_seconds() > 24 * 3600:  # 24 hours in seconds
                print("🔄 Creating automatic backup...")
                return self.create_backup()
            else:
                print(f"✅ Recent backup exists: {latest_backup[0]} ({int(time_diff.total_seconds() / 3600)} hours ago)")
                return None
                
        except Exception as e:
            print(f"❌ Auto backup failed: {e}")
            return None
    
    def list_backups(self):
        """List all available backups"""
        backups = []
        if os.path.exists(self.backup_dir):
            for file in os.listdir(self.backup_dir):
                if file.startswith("accounting_backup_") and file.endswith(".db"):
                    file_path = os.path.join(self.backup_dir, file)
                    file_time = os.path.getctime(file_path)
                    backups.append((file, datetime.fromtimestamp(file_time)))
        
        return sorted(backups, key=lambda x: x[1], reverse=True)
    
    def restore_backup(self, backup_filename):
        """Restore database from a backup file"""
        try:
            backup_path = os.path.join(self.backup_dir, backup_filename)
            if not os.path.exists(backup_path):
                print(f"❌ Backup file not found: {backup_filename}")
                return False
            
            # Create a backup of current database before restore
            print("🔄 Creating backup of current database before restore...")
            self.create_backup()
            
            # Restore from backup
            shutil.copy2(backup_path, self.db_path)
            print(f"✅ Database restored from: {backup_filename}")
            return True
        except Exception as e:
            print(f"❌ Restore failed: {e}")
            return False
# modules/backup.py
import sqlite3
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
    
    def restore_backup(self, backup_file):
        """Restore database from backup"""
        try:
            shutil.copy2(backup_file, self.db_path)
            print(f"✅ Database restored from: {backup_file}")
            return True
        except Exception as e:
            print(f"❌ Restore failed: {e}")
            return False
    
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
    
    def auto_backup(self):
        """Automatically create backup if it's been a while"""
        backups = self.list_backups()
        if not backups:
            return self.create_backup()
        
        latest_backup_time = backups[0][1]
        time_diff = datetime.now() - latest_backup_time
        
        # Backup if last backup was more than 24 hours ago
        if time_diff.total_seconds() > 24 * 3600:
            return self.create_backup()
        
        return None
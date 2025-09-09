"""
Database backup and restore utilities for GreenOps Copilot.
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple

# Add the parent directory to the path
sys.path.append(str(Path(__file__).parent.parent))

from app.config import settings
from app.db.database import engine

# Backup directory
BACKUP_DIR = Path("backups")

def ensure_backup_dir() -> Path:
    """Ensure the backup directory exists and return its path."""
    BACKUP_DIR.mkdir(exist_ok=True)
    return BACKUP_DIR

def get_backup_filename(prefix: str = "backup") -> Tuple[Path, str]:
    """Generate a backup filename with timestamp."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{prefix}_{timestamp}"
    return BACKUP_DIR / filename, filename

def backup_sqlite() -> Tuple[bool, str]:
    """Backup a SQLite database."""
    db_path = Path(settings.DATABASE_URL.replace("sqlite:///", ""))
    if not db_path.exists():
        return False, f"Database file not found: {db_path}"
    
    backup_dir = ensure_backup_dir()
    backup_path, _ = get_backup_filename("sqlite")
    backup_path = backup_path.with_suffix(".db")
    
    try:
        shutil.copy2(db_path, backup_path)
        return True, f"Backup created at: {backup_path}"
    except Exception as e:
        return False, f"Error creating backup: {str(e)}"

def backup_postgres() -> Tuple[bool, str]:
    """Backup a PostgreSQL database using pg_dump."""
    from urllib.parse import urlparse
    
    url = urlparse(settings.DATABASE_URL)
    if not url.hostname or not url.username or not url.password or not url.path[1:]:
        return False, "Invalid PostgreSQL URL format"
    
    backup_dir = ensure_backup_dir()
    backup_path, _ = get_backup_filename("postgresql")
    backup_file = backup_path.with_suffix(".sql")
    
    cmd = [
        "pg_dump",
        f"--host={url.hostname}",
        f"--port={url.port or 5432}",
        f"--username={url.username}",
        f"--dbname={url.path[1:]}",  # Remove leading slash
        "--no-password",  # Will prompt for password if needed
        "--format=custom",  # Custom format for better compression
        f"--file={backup_file}"
    ]
    
    try:
        env = os.environ.copy()
        env["PGPASSWORD"] = url.password
        
        result = subprocess.run(
            cmd,
            env=env,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        if result.returncode == 0:
            return True, f"Backup created at: {backup_file}"
        else:
            return False, f"pg_dump failed: {result.stderr}"
    
    except subprocess.CalledProcessError as e:
        return False, f"Error running pg_dump: {str(e)}\n{e.stderr}"
    except Exception as e:
        return False, f"Error creating backup: {str(e)}"

def restore_sqlite(backup_path: Path) -> Tuple[bool, str]:
    """Restore a SQLite database from backup."""
    if not backup_path.exists():
        return False, f"Backup file not found: {backup_path}"
    
    db_path = Path(settings.DATABASE_URL.replace("sqlite:///", ""))
    
    try:
        # Create a backup of the current database
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.copy2(db_path, db_path.parent / f"{db_path.stem}_before_restore_{timestamp}{db_path.suffix}")
        
        # Restore from backup
        shutil.copy2(backup_path, db_path)
        return True, f"Database restored from: {backup_path}"
    
    except Exception as e:
        return False, f"Error restoring from backup: {str(e)}"

def restore_postgres(backup_path: Path) -> Tuple[bool, str]:
    """Restore a PostgreSQL database from backup."""
    if not backup_path.exists():
        return False, f"Backup file not found: {backup_path}"
    
    from urllib.parse import urlparse
    
    url = urlparse(settings.DATABASE_URL)
    if not url.hostname or not url.username or not url.password or not url.path[1:]:
        return False, "Invalid PostgreSQL URL format"
    
    # Create a backup of the current database first
    success, message = backup_postgres()
    if not success:
        return False, f"Failed to create backup before restore: {message}"
    
    cmd = [
        "pg_restore",
        "--clean",
        "--if-exists",
        "--no-owner",
        "--no-privileges",
        f"--host={url.hostname}",
        f"--port={url.port or 5432}",
        f"--username={url.username}",
        f"--dbname={url.path[1:]}",  # Remove leading slash
        "--no-password",  # Will prompt for password if needed
        str(backup_path)
    ]
    
    try:
        env = os.environ.copy()
        env["PGPASSWORD"] = url.password
        
        result = subprocess.run(
            cmd,
            env=env,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        if result.returncode == 0:
            return True, f"Database restored from: {backup_path}"
        else:
            return False, f"pg_restore failed: {result.stderr}"
    
    except subprocess.CalledProcessError as e:
        return False, f"Error running pg_restore: {str(e)}\n{e.stderr}"
    except Exception as e:
        return False, f"Error restoring from backup: {str(e)}"

def list_backups() -> Tuple[bool, str]:
    """List all available backups."""
    if not BACKUP_DIR.exists():
        return False, "No backups found. Backup directory does not exist."
    
    backups = sorted(BACKUP_DIR.glob("*"))
    if not backups:
        return False, "No backups found in the backup directory."
    
    result = ["Available backups:", ""]
    for i, backup in enumerate(backups, 1):
        size_mb = backup.stat().st_size / (1024 * 1024)
        mtime = datetime.fromtimestamp(backup.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        result.append(f"{i}. {backup.name} ({size_mb:.2f} MB, {mtime})")
    
    return True, "\n".join(result)

def main():
    """Main entry point for database backup/restore."""
    parser = argparse.ArgumentParser(description="Database backup and restore utilities")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Backup command
    backup_parser = subparsers.add_parser("backup", help="Create a database backup")
    
    # Restore command
    restore_parser = subparsers.add_parser("restore", help="Restore database from backup")
    restore_parser.add_argument("backup_file", nargs="?", help="Path to the backup file")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List available backups")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Determine database type
    is_postgres = settings.DATABASE_URL.startswith("postgresql://")
    
    if args.command == "backup":
        print("💾 Creating database backup...")
        if is_postgres:
            success, message = backup_postgres()
        else:
            success, message = backup_sqlite()
        
        if success:
            print(f"✅ {message}")
            return 0
        else:
            print(f"❌ {message}", file=sys.stderr)
            return 1
    
    elif args.command == "restore":
        if not args.backup_file:
            print("❌ Please specify a backup file to restore from", file=sys.stderr)
            print("\nAvailable backups:")
            list_backups()
            return 1
        
        backup_path = Path(args.backup_file)
        if not backup_path.is_absolute():
            backup_path = BACKUP_DIR / args.backup_file
        
        print(f"🔄 Restoring database from {backup_path}...")
        
        if is_postgres:
            success, message = restore_postgres(backup_path)
        else:
            success, message = restore_sqlite(backup_path)
        
        if success:
            print(f"✅ {message}")
            return 0
        else:
            print(f"❌ {message}", file=sys.stderr)
            return 1
    
    elif args.command == "list":
        success, message = list_backups()
        if success:
            print(message)
            return 0
        else:
            print(f"❌ {message}", file=sys.stderr)
            return 1
    
    else:
        parser.print_help()
        return 1

if __name__ == "__main__":
    sys.exit(main())

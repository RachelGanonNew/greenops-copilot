"""
Database migration utilities for GreenOps Copilot.

This script provides a command-line interface for managing database migrations
using Alembic.
"""
import os
import sys
from pathlib import Path
from typing import List, Optional

import alembic.config
from alembic import command
from alembic.util.exc import CommandError

# Add the parent directory to the path so we can import app
sys.path.append(str(Path(__file__).parent.parent))

from app.config import settings

# Get the backend directory
BACKEND_DIR = Path(__file__).parent.parent
MIGRATIONS_DIR = BACKEND_DIR / "migrations"

class MigrationManager:
    """Manages database migrations using Alembic."""
    
    def __init__(self):
        """Initialize the migration manager."""
        self.config = self._get_alembic_config()
    
    def _get_alembic_config(self) -> alembic.config.Config:
        """Get the Alembic configuration."""
        # Create the migrations directory if it doesn't exist
        MIGRATIONS_DIR.mkdir(exist_ok=True)
        
        # Initialize Alembic configuration
        config = alembic.config.Config()
        config.set_main_option('script_location', str(MIGRATIONS_DIR))
        config.set_main_option('sqlalchemy.url', settings.DATABASE_URL)
        
        # Set up logging
        config.attributes['configure_logger'] = False
        
        return config
    
    def init(self) -> bool:
        """Initialize the migrations directory."""
        try:
            # Check if migrations directory is already initialized
            if (MIGRATIONS_DIR / "env.py").exists():
                print("❌ Migrations directory is already initialized.")
                return False
            
            # Initialize the migrations directory
            command.init(self.config, str(MIGRATIONS_DIR), template="generic")
            
            # Update the env.py file with our configuration
            self._update_env_file()
            
            print("✅ Migrations directory initialized successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Error initializing migrations: {e}", file=sys.stderr)
            return False
    
    def _update_env_file(self) -> None:
        """Update the Alembic env.py file with our configuration."""
        env_file = MIGRATIONS_DIR / "env.py"
        
        if not env_file.exists():
            return
        
        # Read the current content
        with open(env_file, 'r') as f:
            content = f.read()
        
        # Add our imports and configuration
        imports = (
            "import os\n"
            "import sys\n"
            "from logging.config import fileConfig\n\n"
            "# Add the app directory to the Python path\n"
            "sys.path.append(os.path.dirname(os.path.dirname(__file__)))\n\n"
            "from app.db.database import Base\n"
            "from app.config import settings\n\n"
        )
        
        # Replace the target_metadata line
        content = content.replace("from logging.config import fileConfig", imports.strip())
        content = content.replace(
            "target_metadata = None",
            "# Get the database URL from settings\n"
            "config.set_main_option('sqlalchemy.url', settings.DATABASE_URL)\n\n"
            "target_metadata = Base.metadata"
        )
        
        # Write the updated content back to the file
        with open(env_file, 'w') as f:
            f.write(content)
    
    def create(self, message: str = None) -> bool:
        """Create a new migration."""
        if not message:
            print("❌ Please provide a message for the migration (-m/--message)", file=sys.stderr)
            return False
        
        try:
            command.revision(
                self.config,
                autogenerate=True,
                message=message,
                rev_id=None,
                version_path=None,
                branch_label=None,
                depends_on=None,
                head='head',
                splice=False,
                version_table='alembic_version',
                depends_on_pk=False
            )
            print(f"✅ Created migration: {message}")
            return True
            
        except CommandError as e:
            if "Target database is not up to date" in str(e):
                print("❌ Cannot create migration: database is not up to date. Run 'upgrade' first.", file=sys.stderr)
            else:
                print(f"❌ Error creating migration: {e}", file=sys.stderr)
            return False
        except Exception as e:
            print(f"❌ Error creating migration: {e}", file=sys.stderr)
            return False
    
    def upgrade(self, revision: str = "head") -> bool:
        """Upgrade the database to the specified revision."""
        try:
            command.upgrade(self.config, revision)
            print(f"✅ Database upgraded to {revision}")
            return True
        except Exception as e:
            print(f"❌ Error upgrading database: {e}", file=sys.stderr)
            return False
    
    def downgrade(self, revision: str) -> bool:
        """Downgrade the database to the specified revision."""
        try:
            command.downgrade(self.config, revision)
            print(f"✅ Database downgraded to {revision}")
            return True
        except Exception as e:
            print(f"❌ Error downgrading database: {e}", file=sys.stderr)
            return False
    
    def history(self) -> bool:
        """Show the migration history."""
        try:
            command.history(self.config)
            return True
        except Exception as e:
            print(f"❌ Error showing history: {e}", file=sys.stderr)
            return False
    
    def current(self) -> bool:
        """Show the current database revision."""
        try:
            command.current(self.config)
            return True
        except Exception as e:
            print(f"❌ Error showing current revision: {e}", file=sys.stderr)
            return False
    
    def show(self, revision: str) -> bool:
        """Show information about a specific revision."""
        try:
            command.show(self.config, revision)
            return True
        except Exception as e:
            print(f"❌ Error showing revision {revision}: {e}", file=sys.stderr)
            return False

def main():
    """Main entry point for the migration script."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Database migration utilities")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Init command
    init_parser = subparsers.add_parser("init", help="Initialize the migrations directory")
    
    # Create command
    create_parser = subparsers.add_parser("create", help="Create a new migration")
    create_parser.add_argument("-m", "--message", required=True, help="Migration message")
    
    # Upgrade command
    upgrade_parser = subparsers.add_parser("upgrade", help="Upgrade the database")
    upgrade_parser.add_argument("revision", nargs="?", default="head", help="Target revision (default: head)")
    
    # Downgrade command
    downgrade_parser = subparsers.add_parser("downgrade", help="Downgrade the database")
    downgrade_parser.add_argument("revision", help="Target revision")
    
    # History command
    history_parser = subparsers.add_parser("history", help="Show migration history")
    
    # Current command
    current_parser = subparsers.add_parser("current", help="Show current revision")
    
    # Show command
    show_parser = subparsers.add_parser("show", help="Show revision information")
    show_parser.add_argument("revision", help="Revision to show")
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Initialize the migration manager
    manager = MigrationManager()
    
    # Execute the command
    if args.command == "init":
        success = manager.init()
    elif args.command == "create":
        success = manager.create(args.message)
    elif args.command == "upgrade":
        success = manager.upgrade(args.revision)
    elif args.command == "downgrade":
        success = manager.downgrade(args.revision)
    elif args.command == "history":
        success = manager.history()
    elif args.command == "current":
        success = manager.current()
    elif args.command == "show":
        success = manager.show(args.revision)
    else:
        print(f"❌ Unknown command: {args.command}", file=sys.stderr)
        return 1
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())

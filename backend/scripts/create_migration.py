"""
Create a new database migration using Alembic.
"""
import os
import sys
from pathlib import Path
from alembic.config import Config
from alembic import command

def create_migration(message: str = None):
    """Create a new database migration.
    
    Args:
        message: Optional message describing the migration
    """
    # Get the directory containing this script
    script_dir = Path(__file__).parent
    backend_dir = script_dir.parent
    project_root = backend_dir.parent
    
    # Set up the Alembic configuration
    alembic_cfg = Config()
    alembic_cfg.set_main_option("script_location", str(backend_dir / "migrations"))
    alembic_cfg.set_main_option("sqlalchemy.url", os.getenv("DATABASE_URL", "sqlite:///./ecocommit.db"))
    
    # Import all models to ensure they are registered with SQLAlchemy
    sys.path.append(str(backend_dir))
    from app.models import Base  # noqa: F401
    
    # Create the migration
    command.revision(
        config=alembic_cfg,
        autogenerate=True,
        message=message or "auto-generated migration",
    )

def upgrade_database(revision: str = "head"):
    """Upgrade the database to the specified revision.
    
    Args:
        revision: The revision to upgrade to (default: "head")
    """
    # Get the directory containing this script
    script_dir = Path(__file__).parent
    backend_dir = script_dir.parent
    
    # Set up the Alembic configuration
    alembic_cfg = Config()
    alembic_cfg.set_main_option("script_location", str(backend_dir / "migrations"))
    alembic_cfg.set_main_option("sqlalchemy.url", os.getenv("DATABASE_URL", "sqlite:///./ecocommit.db"))
    
    # Run the upgrade
    command.upgrade(alembic_cfg, revision)

def downgrade_database(revision: str):
    """Downgrade the database to the specified revision.
    
    Args:
        revision: The revision to downgrade to
    """
    # Get the directory containing this script
    script_dir = Path(__file__).parent
    backend_dir = script_dir.parent
    
    # Set up the Alembic configuration
    alembic_cfg = Config()
    alembic_cfg.set_main_option("script_location", str(backend_dir / "migrations"))
    alembic_cfg.set_main_option("sqlalchemy.url", os.getenv("DATABASE_URL", "sqlite:///./ecocommit.db"))
    
    # Run the downgrade
    command.downgrade(alembic_cfg, revision)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Database migration utilities")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Create migration command
    create_parser = subparsers.add_parser("create", help="Create a new migration")
    create_parser.add_argument("-m", "--message", help="Migration message")
    
    # Upgrade command
    upgrade_parser = subparsers.add_parser("upgrade", help="Upgrade database")
    upgrade_parser.add_argument("revision", nargs="?", default="head", help="Revision to upgrade to")
    
    # Downgrade command
    downgrade_parser = subparsers.add_parser("downgrade", help="Downgrade database")
    downgrade_parser.add_argument("revision", help="Revision to downgrade to")
    
    args = parser.parse_args()
    
    if args.command == "create":
        create_migration(args.message)
    elif args.command == "upgrade":
        upgrade_database(args.revision)
    elif args.command == "downgrade":
        downgrade_database(args.revision)
    else:
        parser.print_help()
        sys.exit(1)

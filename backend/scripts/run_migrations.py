"""
Run database migrations for GreenOps Copilot.

This script provides a convenient way to run database migrations and other
setup tasks.
"""
import argparse
import os
import sys
from pathlib import Path

def run_command(cmd: str, cwd: str = None) -> bool:
    """Run a shell command and return True if successful."""
    import subprocess
    
    print(f"Running: {cmd}")
    try:
        subprocess.run(cmd, shell=True, check=True, cwd=cwd)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Command failed with error: {e}", file=sys.stderr)
        return False

def setup_database():
    """Run the database setup process."""
    backend_dir = Path(__file__).parent.parent
    scripts_dir = backend_dir / "scripts"
    
    print("🔧 Setting up database...")
    
    # Initialize the database
    if not run_command("python -m scripts.init_db", str(backend_dir)):
        return False
    
    # Set up migrations
    if not run_command("python -m scripts.setup_database", str(backend_dir)):
        return False
    
    print("✅ Database setup completed successfully!")
    return True

def seed_database():
    """Seed the database with test data."""
    backend_dir = Path(__file__).parent.parent
    
    print("🌱 Seeding database with test data...")
    
    if not run_command("python -m scripts.seed_database", str(backend_dir)):
        return False
    
    print("✅ Database seeded successfully!")
    return True

def run_migrations():
    """Run pending database migrations."""
    backend_dir = Path(__file__).parent.parent
    
    print("🔄 Running database migrations...")
    
    if not run_command("alembic upgrade head", str(backend_dir)):
        return False
    
    print("✅ Database migrations applied successfully!")
    return True

def create_migration(message: str = None):
    """Create a new database migration."""
    backend_dir = Path(__file__).parent.parent
    
    print("📝 Creating new database migration...")
    
    cmd = "alembic revision --autogenerate"
    if message:
        cmd += f' -m "{message}"'
    
    if not run_command(cmd, str(backend_dir)):
        return False
    
    print("✅ New migration created!")
    return True

def main():
    """Main entry point for database management."""
    parser = argparse.ArgumentParser(description="Manage the GreenOps Copilot database")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Setup command
    setup_parser = subparsers.add_parser("setup", help="Set up the database")
    
    # Seed command
    seed_parser = subparsers.add_parser("seed", help="Seed the database with test data")
    
    # Migrate command
    migrate_parser = subparsers.add_parser("migrate", help="Run database migrations")
    
    # Create migration command
    create_parser = subparsers.add_parser("create-migration", help="Create a new migration")
    create_parser.add_argument("-m", "--message", help="Migration message")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    if args.command == "setup":
        return 0 if setup_database() else 1
    elif args.command == "seed":
        return 0 if seed_database() else 1
    elif args.command == "migrate":
        return 0 if run_migrations() else 1
    elif args.command == "create-migration":
        return 0 if create_migration(args.message) else 1
    else:
        print(f"Unknown command: {args.command}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())

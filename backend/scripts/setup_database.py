"""
Database setup and migration utilities for GreenOps Copilot.
"""
import os
import sys
import subprocess
from pathlib import Path
from typing import Optional

def run_command(cmd: str, cwd: Optional[Path] = None) -> int:
    """Run a shell command and return the exit code."""
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd)
    return result.returncode

def setup_alembic():
    """Set up Alembic for database migrations."""
    # Get the backend directory
    backend_dir = Path(__file__).parent.parent
    
    # Check if migrations directory exists
    migrations_dir = backend_dir / "migrations"
    if not migrations_dir.exists():
        print("Initializing Alembic...")
        # Initialize Alembic
        cmd = f"alembic init {migrations_dir}"
        if run_command(cmd, str(backend_dir)) != 0:
            print("❌ Failed to initialize Alembic", file=sys.stderr)
            return False
        
        # Update the Alembic configuration
        env_py = migrations_dir / "env.py"
        if env_py.exists():
            with open(env_py, 'r') as f:
                content = f.read()
            
            # Update the configuration to use our models
            content = content.replace(
                "from logging.config import fileConfig",
                "import os
import sys
from logging.config import fileConfig

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))"
            )
            
            content = content.replace(
                "target_metadata = None",
                "from app.models import Base
from app.db.database import SQLALCHEMY_DATABASE_URL

# Use our database URL
alembic_config = config.get_section("alembic")
alembic_config["sqlalchemy.url"] = SQLALCHEMY_DATABASE_URL

target_metadata = Base.metadata"
            )
            
            with open(env_py, 'w') as f:
                f.write(content)
            
            print("✅ Alembic configuration updated")
        
        print("✅ Alembic initialized successfully")
    else:
        print("✅ Alembic is already set up")
    
    return True

def create_initial_migration():
    """Create an initial database migration."""
    backend_dir = Path(__file__).parent.parent
    
    # Create a new migration
    cmd = "alembic revision --autogenerate -m \"Initial migration\""
    if run_command(cmd, str(backend_dir)) != 0:
        print("❌ Failed to create initial migration", file=sys.stderr)
        return False
    
    print("✅ Initial migration created")
    return True

def run_migrations():
    """Run all pending migrations."""
    backend_dir = Path(__file__).parent.parent
    
    # Run migrations
    cmd = "alembic upgrade head"
    if run_command(cmd, str(backend_dir)) != 0:
        print("❌ Failed to run migrations", file=sys.stderr)
        return False
    
    print("✅ Database migrations applied successfully")
    return True

def main():
    """Main entry point for database setup."""
    print("🚀 Setting up database...")
    
    # Set up Alembic
    if not setup_alembic():
        return 1
    
    # Create initial migration if needed
    if not create_initial_migration():
        return 1
    
    # Run migrations
    if not run_migrations():
        return 1
    
    print("✨ Database setup completed successfully!")
    return 0

if __name__ == "__main__":
    sys.exit(main())

"""
Initialize the database with the required tables.
"""
import sys
import os
from pathlib import Path

# Add the parent directory to the path so we can import app
sys.path.append(str(Path(__file__).parent.parent))

from app.db.database import create_tables, engine, Base
from app.config import settings

def main():
    """Create all database tables."""
    print(f"Initializing database at: {settings.DATABASE_URL}")
    try:
        # Import all models to ensure they are registered with SQLAlchemy
        from app.models import (
            User, Repository, RepositoryAnalysis, Optimization,
            Workflow, WorkflowRun, WorkflowAnalysis,
            SlackInstallation, SlackMessage,
            GitHubInstallation, GitHubRepository
        )
        
        # Create all tables
        create_tables()
        print("✅ Database initialized successfully!")
        return 0
    except Exception as e:
        print(f"❌ Error initializing database: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())

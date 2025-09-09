"""
Check database connection and display basic information.
"""
import sys
from pathlib import Path
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

# Add the parent directory to the path so we can import app
sys.path.append(str(Path(__file__).parent.parent))

from app.db.database import engine, SessionLocal
from app.models import Base

def get_database_info():
    """Get information about the database."""
    inspector = inspect(engine)
    
    print("\n📊 Database Information")
    print("=" * 50)
    print(f"Database URL: {engine.url}")
    print(f"Database name: {engine.url.database}")
    print(f"Username: {engine.url.username}")
    print(f"Host: {engine.url.host}")
    print(f"Port: {engine.url.port}")
    print(f"Driver: {engine.url.drivername}")
    
    # Check if we can connect
    try:
        with engine.connect() as conn:
            print("\n🔌 Connection Test: SUCCESS")
            
            # Get database version
            if engine.dialect.name == 'postgresql':
                version = conn.execute(text("SELECT version();")).scalar()
                print(f"\nPostgreSQL Version: {version}")
            elif engine.dialect.name == 'sqlite':
                version = conn.execute(text("SELECT sqlite_version();")).scalar()
                print(f"\nSQLite Version: {version}")
            
    except Exception as e:
        print(f"\n❌ Connection Test: FAILED - {str(e)}")
        return False
    
    return True

def check_tables():
    """Check if all expected tables exist."""
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())
    
    # Get all table names from models
    expected_tables = set(Base.metadata.tables.keys())
    
    print("\n📋 Table Status")
    print("=" * 50)
    
    # Check for missing tables
    missing_tables = expected_tables - existing_tables
    if missing_tables:
        print("❌ Missing tables:")
        for table in sorted(missing_tables):
            print(f"  - {table}")
    else:
        print("✅ All expected tables exist")
    
    # Check for extra tables
    extra_tables = existing_tables - expected_tables
    if extra_tables:
        print("\n⚠️  Extra tables in database:")
        for table in sorted(extra_tables):
            print(f"  - {table}")
    
    # Show table row counts
    print("\n📈 Table Row Counts")
    print("=" * 50)
    
    db = SessionLocal()
    try:
        for table_name in sorted(existing_tables):
            try:
                count = db.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
                print(f"{table_name}: {count:,} rows")
            except Exception as e:
                print(f"{table_name}: Error - {str(e)}")
    finally:
        db.close()

def check_migrations():
    """Check the status of database migrations."""
    print("\n🔄 Migration Status")
    print("=" * 50)
    
    try:
        from alembic.migration import MigrationContext
        from alembic.script import ScriptDirectory
        from alembic.config import Config
        
        backend_dir = Path(__file__).parent.parent
        config = Config()
        config.set_main_option("script_location", str(backend_dir / "migrations"))
        config.set_main_option("sqlalchemy.url", str(engine.url))
        
        # Get current database revision
        context = MigrationContext.configure(engine.connect())
        current_rev = context.get_current_revision()
        
        # Get all available revisions
        script = ScriptDirectory.from_config(config)
        head_rev = script.get_current_head()
        
        if current_rev:
            print(f"Current revision: {current_rev}")
            print(f"Head revision: {head_rev}")
            
            if current_rev == head_rev:
                print("✅ Database is up to date")
            else:
                print("❌ Database is not up to date")
                print("Run 'python -m scripts.run_migrations migrate' to update")
        else:
            print("No migrations have been applied")
            print("Run 'python -m scripts.run_migrations setup' to initialize the database")
    
    except Exception as e:
        print(f"Error checking migrations: {str(e)}")
        print("Make sure Alembic is properly configured")

def main():
    """Main entry point."""
    print("🔍 GreenOps Copilot - Database Check")
    print("=" * 50)
    
    if not get_database_info():
        return 1
    
    check_tables()
    check_migrations()
    
    print("\n✨ Database check completed!")
    return 0

if __name__ == "__main__":
    sys.exit(main())

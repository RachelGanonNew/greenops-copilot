from database import engine, Base
from sqlalchemy import inspect

def print_schema():
    inspector = inspect(engine)
    for table_name in inspector.get_table_names():
        print(f"\nTable: {table_name}")
        print("-" * 50)
        for column in inspector.get_columns(table_name):
            print(f"{column['name']}: {column['type']}")

if __name__ == "__main__":
    print("Database Schema:")
    print("=" * 50)
    print_schema()

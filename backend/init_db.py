import os
import sys
from sqlalchemy import create_engine, MetaData, Table, Column, String, Float, DateTime, Enum, JSON, ForeignKey, text
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.sql import func

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# Import database URL from environment variables
from dotenv import load_dotenv
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ecocommit.db")

# Create SQLAlchemy engine
engine = create_engine(DATABASE_URL)

# Drop all tables if they exist
metadata = MetaData()
metadata.reflect(bind=engine)
metadata.drop_all(bind=engine)

# Create enum types
transaction_source = ENUM('email', 'manual', 'bank_api', name='transactionsource')
transaction_type = ENUM('groceries', 'shopping', 'transport', 'utilities', 'other', name='transactiontype')

# Create tables
users = Table(
    'users', metadata,
    Column('id', String, primary_key=True, index=True),
    Column('email', String, unique=True, index=True, nullable=False),
    Column('name', String, nullable=True),
    Column('created_at', DateTime, server_default=func.now(), nullable=False),
    Column('sustainability_goals', JSON, nullable=True)
)

transactions = Table(
    'transactions', metadata,
    Column('id', String, primary_key=True, index=True),
    Column('user_id', String, ForeignKey('users.id', ondelete='CASCADE'), index=True, nullable=False),
    Column('amount', Float, nullable=False),
    Column('currency', String, server_default='USD', nullable=False),
    Column('merchant', String, nullable=False),
    Column('category', transaction_type, nullable=False),
    Column('date', DateTime, nullable=False, index=True),
    Column('source', transaction_source, nullable=False),
    Column('raw_data', JSON, nullable=True),
    Column('carbon_impact_kg', Float, nullable=True),
    Column('created_at', DateTime, server_default=func.now(), nullable=False)
)

carbon_footprints = Table(
    'carbon_footprints', metadata,
    Column('id', String, primary_key=True, index=True),
    Column('user_id', String, ForeignKey('users.id', ondelete='CASCADE'), index=True, nullable=False),
    Column('date', DateTime, server_default=func.now(), nullable=False, index=True),
    Column('total_kg', Float, nullable=False),
    Column('by_category', JSON, nullable=False)
)

sustainable_products = Table(
    'sustainable_products', metadata,
    Column('id', String, primary_key=True, index=True),
    Column('name', String, nullable=False, index=True),
    Column('category', String, nullable=False, index=True),
    Column('description', String, nullable=True),
    Column('carbon_footprint_kg', Float, nullable=True),
    Column('alternatives', JSON, nullable=True),
    Column('source', String, nullable=True),
    Column('created_at', DateTime, server_default=func.now(), nullable=False)
)

def init_db():
    # Create all tables
    metadata.create_all(bind=engine)
    print("Database tables created successfully!")
    
    # Add some sample data
    with engine.connect() as connection:
        # Add a sample user
        user_id = "user_123"
        connection.execute(
            users.insert().values(
                id=user_id,
                email="test@example.com",
                name="Test User",
                sustainability_goals={"target_footprint_kg": 100, "target_date": "2024-12-31"}
            )
        )
        
        # Add sample transactions
        sample_transactions = [
            {
                "id": "tx_001",
                "user_id": user_id,
                "amount": 75.50,
                "merchant": "Local Grocery Store",
                "category": "groceries",
                "date": "2024-08-15T10:30:00",
                "source": "manual",
                "carbon_impact_kg": 37.75  # 75.50 * 0.5 (groceries factor)
            },
            {
                "id": "tx_002",
                "user_id": user_id,
                "amount": 120.00,
                "merchant": "Online Retailer",
                "category": "shopping",
                "date": "2024-08-16T14:15:00",
                "source": "email",
                "carbon_impact_kg": 96.00  # 120.00 * 0.8 (shopping factor)
            },
            {
                "id": "tx_003",
                "user_id": user_id,
                "amount": 45.00,
                "merchant": "Gas Station",
                "category": "transport",
                "date": "2024-08-17T08:45:00",
                "source": "bank_api",
                "carbon_impact_kg": 54.00  # 45.00 * 1.2 (transport factor)
            }
        ]
        
        for tx in sample_transactions:
            connection.execute(transactions.insert().values(**tx))
        
        # Add sample carbon footprint
        connection.execute(
            carbon_footprints.insert().values(
                id="cf_001",
                user_id=user_id,
                total_kg=187.75,  # Sum of all sample transactions
                by_category={
                    "groceries": 37.75,
                    "shopping": 96.00,
                    "transport": 54.00,
                    "utilities": 0.0,
                    "other": 0.0
                }
            )
        )
        
        # Add sample sustainable products
        sample_products = [
            {
                "id": "prod_001",
                "name": "Organic Cotton T-Shirt",
                "category": "clothing",
                "description": "100% organic cotton, fair trade certified",
                "carbon_footprint_kg": 2.5,
                "alternatives": [
                    {
                        "type": "second_hand",
                        "description": "Buy second-hand clothing",
                        "potential_savings_kg": 2.0
                    }
                ]
            },
            {
                "id": "prod_002",
                "name": "Reusable Water Bottle",
                "category": "home",
                "description": "Stainless steel, BPA-free",
                "carbon_footprint_kg": 1.2,
                "alternatives": []
            }
        ]
        
        for prod in sample_products:
            connection.execute(sustainable_products.insert().values(**prod))
        
        print("Sample data added successfully!")

if __name__ == "__main__":
    init_db()

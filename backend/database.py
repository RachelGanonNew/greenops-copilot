from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Enum, JSON, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session
from datetime import datetime
import enum
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database URL - Use SQLite for development, PostgreSQL for production
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ecocommit.db")

# Create SQLAlchemy engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Enums
class TransactionSource(str, enum.Enum):
    EMAIL = "email"
    MANUAL = "manual"
    BANK_API = "bank_api"

class TransactionType(str, enum.Enum):
    # Food
    GROCERIES = "groceries"
    DINING = "dining"
    COFFEE = "coffee"
    
    # Shopping
    CLOTHING = "clothing"
    ELECTRONICS = "electronics"
    HOME = "home"
    BEAUTY = "beauty"
    
    # Transport
    PUBLIC_TRANSPORT = "public_transport"
    RIDE_SHARE = "ride_share"
    CAR_RENTAL = "car_rental"
    FLIGHTS = "flights"
    
    # Home
    UTILITIES = "utilities"
    RENEWABLES = "renewables"
    
    # Other
    ENTERTAINMENT = "entertainment"
    HEALTH = "health"
    EDUCATION = "education"
    OTHER = "other"

# Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    sustainability_goals = Column(JSON, default={})
    
    # Relationships
    transactions = relationship("Transaction", back_populates="user")
    carbon_footprints = relationship("CarbonFootprint", back_populates="user")

class SustainabilityImpact(Base):
    __tablename__ = "sustainability_impacts"
    
    id = Column(String, primary_key=True, index=True)
    transaction_id = Column(String, ForeignKey("transactions.id"), unique=True)
    carbon_footprint_kg = Column(Float, default=0.0)
    water_usage_liters = Column(Float, default=0.0)
    waste_generated_kg = Column(Float, default=0.0)
    is_eco_friendly = Column(Boolean, default=False)
    eco_rating = Column(Float, default=0.0)  # 0-10 scale
    sustainability_notes = Column(String, nullable=True)
    certifications = Column(JSON, default=list)  # e.g., ["organic", "fair_trade"]
    
    # Relationship
    transaction = relationship("Transaction", back_populates="sustainability_impact")

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    merchant = Column(String, nullable=False)
    category = Column(Enum(TransactionType), nullable=False)
    date = Column(DateTime, default=datetime.utcnow)
    source = Column(Enum(TransactionSource), nullable=False)
    raw_data = Column(JSON)
    carbon_impact_kg = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="transactions")
    sustainability_impact = relationship("SustainabilityImpact", back_populates="transaction", uselist=False, cascade="all, delete-orphan")

class CarbonFootprint(Base):
    __tablename__ = "carbon_footprints"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    date = Column(DateTime, default=datetime.utcnow, index=True)
    total_kg = Column(Float, nullable=False)
    by_category = Column(JSON, nullable=False)  # Stores category-wise breakdown
    
    # Relationships
    user = relationship("User", back_populates="carbon_footprints")

class SustainableProduct(Base):
    __tablename__ = "sustainable_products"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    description = Column(String)
    carbon_footprint_kg = Column(Float)
    alternatives = Column(JSON)  # List of more sustainable alternatives
    source = Column(String)  # Source of the product data
    created_at = Column(DateTime, default=datetime.utcnow)

# Create all tables
def create_tables():
    Base.metadata.create_all(bind=engine)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

if __name__ == "__main__":
    create_tables()
    print("Database tables created successfully!")

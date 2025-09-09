from fastapi import FastAPI, HTTPException, Depends, status, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel, EmailStr, validator, Field
from typing import List, Optional, Dict, Any, Union, Literal
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import requests
import json
from enum import Enum
import uuid
import logging
import asyncio
from typing import List
import json

# AI Agent
from services.ai_agent import EcoCommitAgent, AgentAction
from services.greenops import analyze_repo_structure, format_slack_summary, stub_create_github_pr, fetch_github_repo_tree

# Rate limiting
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Database and models
from database import (
    SessionLocal, get_db,
    User as DBUser,
    Transaction as DBTransaction,
    CarbonFootprint as DBCarbonFootprint,
    TransactionSource,
    TransactionType,
    SustainableProduct
)
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Initialize FastAPI with rate limiting
limiter = Limiter(key_func=get_remote_address)
app = FastAPI(
    title="EcoCommit API",
    description="AI-powered sustainable living assistant to reduce carbon footprint",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Add rate limiting
def custom_rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={"detail": f"Rate limit exceeded: {exc.detail}"},
        headers={"Retry-After": str(exc.retry_after)}
    )

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, custom_rate_limit_exceeded_handler)

# Trusted hosts
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "ecocommit.vercel.app", "api.ecocommit.app"],
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=json.loads(os.getenv("ALLOWED_ORIGINS", "[\"*\"]")),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Carbon factors (kg CO2e per $1 spent)
# Carbon factors (kg CO2e per $1 spent)
CARBON_FACTORS = {
    # Food
    TransactionType.GROCERIES: 0.5,
    TransactionType.DINING: 0.8,
    TransactionType.COFFEE: 0.3,
    
    # Shopping
    TransactionType.CLOTHING: 0.8,
    TransactionType.ELECTRONICS: 1.2,
    
    # Transportation
    TransactionType.PUBLIC_TRANSPORT: 0.1,
    TransactionType.RIDE_SHARE: 0.3,
    TransactionType.CAR_RENTAL: 0.4,
    TransactionType.FLIGHTS: 2.5,
    TransactionType.UTILITIES: 1.5,
    TransactionType.OTHER: 0.3
}

# Constants
DEFAULT_PAGE_SIZE = 20

# Pydantic Models (API Schemas)
class UserBase(BaseModel):
    email: EmailStr
    name: Optional[str] = None

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: str
    created_at: datetime
    sustainability_goals: Dict[str, Any]

    class Config:
        orm_mode = True

class SustainabilityImpactBase(BaseModel):
    carbon_footprint_kg: float = 0.0
    water_usage_liters: float = 0.0
    waste_generated_kg: float = 0.0
    is_eco_friendly: bool = False
    eco_rating: float = 0.0
    sustainability_notes: Optional[str] = None
    certifications: List[str] = []

class TransactionBase(BaseModel):
    amount: float
    currency: str = "USD"
    merchant: str
    category: TransactionType
    date: datetime
    source: TransactionSource
    raw_data: Optional[Dict[str, Any]] = None
    sustainability_impact: Optional[SustainabilityImpactBase] = None

class TransactionCreate(TransactionBase):
    pass

class TransactionResponse(TransactionBase):
    id: str
    user_id: str
    carbon_impact_kg: Optional[float]
    created_at: datetime
    sustainability_impact: Optional[SustainabilityImpactBase] = None
    
    class Config:
        orm_mode = True

class CarbonFootprintBase(BaseModel):
    total_kg: float
    by_category: Dict[str, float]

class CarbonFootprintResponse(CarbonFootprintBase):
    id: str
    user_id: str
    date: datetime
    savings_opportunities: List[Dict[str, Any]] = []

    class Config:
        orm_mode = True

class SustainabilityGoal(BaseModel):
    target_footprint_kg: float
    target_date: datetime
    categories_to_reduce: List[TransactionType]

# Request/Response Models
from typing import Generic, TypeVar, List, Any

T = TypeVar('T')

class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int

# Helper Functions
def calculate_carbon_footprint(amount: float, category: TransactionType) -> float:
    """Calculate estimated carbon footprint for a transaction"""
    return amount * CARBON_FACTORS.get(category, 0.3)

def get_savings_opportunities(transaction: DBTransaction) -> List[Dict[str, Any]]:
    """Find sustainable alternatives for a purchase"""
    opportunities = []
    
    # Example opportunities - in a real app, this would query a product database
    if transaction.category == TransactionType.GROCERIES:
        opportunities.append({
            "type": "local_produce",
            "description": "Buy from local farmers markets",
            "potential_savings_kg": 2.5,
            "reason": "Reduces transportation emissions"
        })
    
    if transaction.amount > 50:  # For larger purchases
        opportunities.append({
            "type": "second_hand",
            "description": "Consider buying second-hand",
            "potential_savings_kg": 5.0,
            "reason": "Extends product lifecycle"
        })
    
    return opportunities

def update_user_footprint(db: Session, user_id: str):
    """Update a user's carbon footprint based on their transactions"""
    # Get all transactions for the user
    transactions = db.query(DBTransaction).filter(
        DBTransaction.user_id == user_id
    ).all()
    
    # Calculate total and by-category footprint
    total_kg = sum(t.carbon_impact_kg or 0 for t in transactions)
    by_category = {}
    
    for category in TransactionType:
        cat_transactions = [t for t in transactions if t.category == category]
        by_category[category.value] = sum(t.carbon_impact_kg or 0 for t in cat_transactions)
    
    # Save the footprint
    footprint = DBCarbonFootprint(
        id=str(uuid.uuid4()),
        user_id=user_id,
        total_kg=total_kg,
        by_category=by_category
    )
    
    db.add(footprint)
    db.commit()
    db.refresh(footprint)
    
    return footprint

# API Endpoints

# Health Check
@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }

# User Endpoints
@app.post("/api/users/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user"""
    # Check if user already exists
    db_user = db.query(DBUser).filter(DBUser.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    db_user = DBUser(
        id=str(uuid.uuid4()),
        email=user.email,
        name=user.name,
        sustainability_goals={}
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

@app.get("/api/users/{user_id}", response_model=UserResponse)
def read_user(user_id: str, db: Session = Depends(get_db)):
    """Get user by ID"""
    db_user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

# Transaction Endpoints
@app.post("/api/users/{user_id}/transactions/", response_model=TransactionResponse)
async def create_transaction(
    transaction: TransactionCreate,
    user_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Create a new transaction and calculate its carbon impact"""
    # Check if user exists
    db_user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Calculate carbon impact
    carbon_impact = calculate_carbon_footprint(transaction.amount, transaction.category)
    
    # Create transaction
    db_transaction = DBTransaction(
        id=str(uuid.uuid4()),
        user_id=user_id,
        amount=transaction.amount,
        currency=transaction.currency,
        merchant=transaction.merchant,
        category=transaction.category,
        date=transaction.date,
        source=transaction.source,
        raw_data=transaction.raw_data,
        carbon_impact_kg=carbon_impact
    )
    
    db.add(db_transaction)
    
    # Add sustainability impact if provided
    if transaction.sustainability_impact:
        impact = transaction.sustainability_impact
        db_impact = SustainabilityImpact(
            id=str(uuid.uuid4()),
            transaction_id=db_transaction.id,
            carbon_footprint_kg=impact.carbon_footprint_kg,
            water_usage_liters=impact.water_usage_liters,
            waste_generated_kg=impact.waste_generated_kg,
            is_eco_friendly=impact.is_eco_friendly,
            eco_rating=impact.eco_rating,
            sustainability_notes=impact.sustainability_notes,
            certifications=impact.certifications
        )
        db.add(db_impact)
    
    db.commit()
    db.refresh(db_transaction)
    
    # Update user's carbon footprint in the background
    background_tasks.add_task(update_user_footprint, db, user_id)
    
    return db_transaction

@app.get("/api/users/{user_id}/transactions/", response_model=PaginatedResponse[TransactionResponse])
async def list_user_transactions(
    user_id: str,
    skip: int = 0,
    limit: int = DEFAULT_PAGE_SIZE,
    category: Optional[TransactionType] = None,
    is_eco_friendly: Optional[bool] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """List all transactions for a user with pagination"""
    # Check if user exists
    db_user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Build query
    query = db.query(DBTransaction).filter(DBTransaction.user_id == user_id)
    
    # Apply filters
    if category:
        query = query.filter(DBTransaction.category == category)
    if start_date:
        query = query.filter(DBTransaction.date >= start_date)
    if end_date:
        query = query.filter(DBTransaction.date <= end_date)
    if is_eco_friendly is not None:
        query = query.join(SustainabilityImpact, isouter=True)
        if is_eco_friendly:
            query = query.filter(SustainabilityImpact.is_eco_friendly == True)
        else:
            query = query.filter((SustainabilityImpact.is_eco_friendly == False) | (SustainabilityImpact.is_eco_friendly == None))
    
    # Get total count
    total = query.count()
    
    # Get paginated transactions
    transactions = (
        query
        .options(joinedload(DBTransaction.sustainability_impact))
        .order_by(desc(DBTransaction.date))
        .offset(skip)
        .limit(limit)
        .all()
    )
    
    return {
        "items": transactions,
        "total": total,
        "page": skip // limit + 1,
        "page_size": limit,
        "total_pages": (total + limit - 1) // limit
    }

# AI Agent Endpoints

@app.get("/api/users/{user_id}/ai/actions", response_model=List[Dict[str, Any]])
@limiter.limit("10/minute")
async def get_ai_actions(
    request: Request,
    user_id: str,
    db: Session = Depends(get_db)
):
    """Get personalized AI actions for the user"""
    try:
        agent = EcoCommitAgent(user_id, db)
        actions = await agent.generate_actions()
        return [action.dict() for action in actions]
    except Exception as e:
        logger.error(f"Error getting AI actions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/users/{user_id}/ai/summary", response_model=Dict[str, Any])
@limiter.limit("5/minute")
async def get_ai_summary(
    request: Request,
    user_id: str,
    db: Session = Depends(get_db)
):
    """Get AI-generated weekly sustainability summary"""
    try:
        agent = EcoCommitAgent(user_id, db)
        return await agent.get_weekly_summary()
    except Exception as e:
        logger.error(f"Error getting AI summary: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# GreenOps Copilot Endpoints (MVP)
class RepoAuditRequest(BaseModel):
    repo: str  # e.g. "owner/name"
    repo_files: List[str]
    file_contents: Dict[str, str]

class RepoAuditResponse(BaseModel):
    summary: Dict[str, Any]
    findings: List[Dict[str, Any]]

@app.post("/api/greenops/audit", response_model=RepoAuditResponse)
async def audit_repo(payload: RepoAuditRequest):
    try:
        result = analyze_repo_structure(payload.repo_files, payload.file_contents)
        return result
    except Exception as e:
        logger.error(f"Audit error: {e}")
        raise HTTPException(status_code=500, detail="Audit failed")

class CreatePrRequest(BaseModel):
    repo: str
    branch: str = "greenops/optimize"
    title: str
    body: str
    changes: List[Dict[str, Any]]

@app.post("/api/greenops/create_pr")
async def create_pr(payload: CreatePrRequest):
    try:
        pr = stub_create_github_pr(payload.repo, payload.branch, payload.title, payload.body, payload.changes)
        return pr
    except Exception as e:
        logger.error(f"PR create error: {e}")
        raise HTTPException(status_code=500, detail="PR creation failed")

class SlackSummaryRequest(BaseModel):
    repo: str
    findings: List[Dict[str, Any]]

@app.post("/api/greenops/slack_summary")
async def slack_summary(payload: SlackSummaryRequest):
    try:
        return format_slack_summary(payload.repo, payload.findings)
    except Exception as e:
        logger.error(f"Slack summary error: {e}")
        raise HTTPException(status_code=500, detail="Slack summary failed")

class SlackActionRequest(BaseModel):
    action_id: str  # e.g., "approve_merge" | "ask_revision"
    repo: str
    findings: List[Dict[str, Any]] = []
    branch: str = "greenops/optimize"

@app.post("/api/greenops/slack_action")
async def slack_action(payload: SlackActionRequest):
    try:
        if payload.action_id == "approve_merge":
            # Aggregate proposed changes from findings
            all_changes: List[Dict[str, Any]] = []
            for f in payload.findings or []:
                for c in f.get("proposed_changes", []) or []:
                    all_changes.append(c)
            pr = stub_create_github_pr(
                payload.repo,
                payload.branch,
                title="GreenOps: Apply recommended optimizations",
                body="This PR applies automated improvements suggested by GreenOps Copilot.",
                changes=all_changes,
            )
            return {"ok": True, "action": payload.action_id, "pr": pr}
        elif payload.action_id == "ask_revision":
            return {"ok": True, "action": payload.action_id, "message": "Requested revision from GreenOps."}
        else:
            return {"ok": False, "error": "unknown_action"}
    except Exception as e:
        logger.error(f"Slack action error: {e}")
        raise HTTPException(status_code=500, detail="Slack action failed")

class GithubFetchRequest(BaseModel):
    repo: str  # owner/name
    branch: str = "main"

@app.post("/api/greenops/github_fetch")
async def github_fetch(payload: GithubFetchRequest):
    try:
        data = fetch_github_repo_tree(payload.repo, payload.branch)
        return data
    except Exception as e:
        logger.error(f"GitHub fetch error: {e}")
        raise HTTPException(status_code=500, detail="GitHub fetch failed")

# WebSocket for real-time AI agent updates
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        self.active_connections[user_id] = websocket

    def disconnect(self, user_id: str):
        if user_id in self.active_connections:
            del self.active_connections[user_id]

    async def send_personal_message(self, message: str, user_id: str):
        if user_id in self.active_connections:
            await self.active_connections[user_id].send_text(message)

manager = ConnectionManager()

@app.websocket("/ws/ai/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming messages if needed
            await websocket.send_text(f"Message received: {data}")
    except WebSocketDisconnect:
        manager.disconnect(user_id)
        await manager.broadcast(f"User {user_id} left the chat")

# Carbon Footprint Endpoints
@app.get("/api/users/{user_id}/footprint", response_model=CarbonFootprintResponse)
async def get_user_footprint(user_id: str, db: Session = Depends(get_db)):
    """
    Get a user's latest carbon footprint with detailed calculations
    """
    from services.carbon_calculator import CarbonCalculator
    
    try:
        # Get user's latest transactions (last 30 days by default)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        transactions = db.query(DBTransaction).filter(
            DBTransaction.user_id == user_id,
            DBTransaction.date >= thirty_days_ago
        ).all()
        
        # Convert SQLAlchemy objects to dictionaries for the calculator
        transaction_dicts = [
            {
                'id': tx.id,
                'amount': float(tx.amount),
                'category': tx.category.value if hasattr(tx.category, 'value') else str(tx.category),
                'date': tx.date.isoformat(),
                'merchant': tx.merchant
            }
            for tx in transactions
        ]
        
        # Calculate carbon footprint using the CarbonCalculator service
        footprint_data = CarbonCalculator.calculate_total_footprint(transaction_dicts)
        savings_opportunities = CarbonCalculator.get_savings_opportunities(transaction_dicts)
        
        # Get or create footprint record
        footprint = db.query(DBCarbonFootprint).filter(
            DBCarbonFootprint.user_id == user_id
        ).order_by(DBCarbonFootprint.date.desc()).first()
        
        if not footprint or (datetime.utcnow() - footprint.date).days >= 1:
            # Create new footprint record if none exists or it's older than a day
            footprint = DBCarbonFootprint(
                id=str(uuid.uuid4()),
                user_id=user_id,
                date=datetime.utcnow(),
                total_kg=footprint_data['total_kg'],
                by_category=footprint_data['by_category']
            )
            db.add(footprint)
            db.commit()
            db.refresh(footprint)
        
        # Get reduction tips for the highest impact category
        highest_impact_category = max(
            footprint_data['by_category'].items(), 
            key=lambda x: x[1],
            default=(None, 0)
        )[0]
        
        reduction_tips = []
        if highest_impact_category:
            reduction_tips = CarbonCalculator.get_emission_reduction_tips(highest_impact_category)
        
        return {
            "id": footprint.id,
            "user_id": footprint.user_id,
            "date": footprint.date,
            "total_kg": footprint.total_kg,
            "by_category": footprint.by_category,
            "savings_opportunities": savings_opportunities,
            "reduction_tips": reduction_tips,
            "highest_impact_category": highest_impact_category
        }
        
    except Exception as e:
        logger.error(f"Error calculating carbon footprint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error calculating carbon footprint"
        )

@app.get("/api/users/{user_id}/footprint/history", response_model=List[CarbonFootprintResponse])
def get_user_footprint_history(
    user_id: str,
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get a user's carbon footprint history"""
    # Check if user exists
    db_user = db.query(DBUser).filter(DBUser.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Calculate date range
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    # Get footprints in date range
    footprints = db.query(DBCarbonFootprint).filter(
        DBCarbonFootprint.user_id == user_id,
        DBCarbonFootprint.date >= start_date,
        DBCarbonFootprint.date <= end_date
    ).order_by(DBCarbonFootprint.date).all()
    
    return footprints

# Scheduled Tasks (Example - would be implemented with Celery/APScheduler in production)
# @app.on_event("startup")
# async def startup_event():
#     # Initialize scheduled tasks here
#     pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        workers=1
    )

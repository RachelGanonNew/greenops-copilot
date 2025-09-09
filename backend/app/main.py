"""
GreenOps Copilot - Main FastAPI Application

This is the main entry point for the GreenOps Copilot backend service.
It sets up the FastAPI application, middleware, and routes.
"""
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import Optional
import logging
import os

from .config import settings
from .api import router as api_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for FastAPI app"""
    # Startup
    logger.info("Starting GreenOps Copilot Backend Service...")
    
    # Check required environment variables
    required_vars = [
        "DESCOPE_PROJECT_ID",
        "GITHUB_CLIENT_ID",
        "SLACK_CLIENT_ID",
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        logger.warning(f"Missing required environment variables: {', '.join(missing_vars)}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down GreenOps Copilot Backend...")

# Create FastAPI app
app = FastAPI(
    title="GreenOps Copilot API",
    description="API for GreenOps Copilot - AI-powered CI/CD optimization tool",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to GreenOps Copilot API",
        "version": "0.1.0",
        "docs": "/api/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

""
Authentication endpoints for GreenOps Copilot
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2AuthorizationCodeBearer
from typing import Optional
import httpx
import os

from ..config import settings
from ..models.user import User, UserInDB, TokenData
from ..services.descope import get_descope_client

router = APIRouter()

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2AuthorizationCodeBearer(
    authorizationUrl=f"https://api.descope.com/oauth2/v1/authorize",
    tokenUrl=f"https://api.descope.com/oauth2/v1/token",
)

async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    """Get the current authenticated user from the token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Verify the token with Descope
        descope_client = get_descope_client()
        token_info = descope_client.validate_session(token)
        
        if not token_info:
            raise credentials_exception
            
        # Extract user information from the token
        user_info = token_info.get("user", {})
        user = User(
            id=user_info.get("id", ""),
            email=user_info.get("email", ""),
            name=user_info.get("name", ""),
            is_active=True,
        )
        
        return user
        
    except Exception as e:
        raise credentials_exception

@router.get("/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user

@router.get("/login")
async def login(redirect_uri: str):
    """Initiate OAuth2 login flow"""
    return {
        "authorization_url": (
            f"https://api.descope.com/oauth2/v1/authorize"
            f"?client_id={settings.DESCOPE_PROJECT_ID}"
            f"&response_type=code"
            f"&redirect_uri={redirect_uri}"
            f"&scope=openid profile email"
        )
    }

@router.post("/token")
async def get_token(code: str, redirect_uri: str):
    """Exchange authorization code for access token"""
    token_url = "https://api.descope.com/oauth2/v1/token"
    
    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect_uri,
        "client_id": settings.DESCOPE_PROJECT_ID,
        "client_secret": settings.DESCOPE_MANAGEMENT_KEY,
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(token_url, data=data)
        
        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization code",
            )
            
        return response.json()

@router.post("/logout")
async def logout(token: str = Depends(oauth2_scheme)):
    """Logout the current user"""
    try:
        descope_client = get_descope_client()
        descope_client.logout(token)
        return {"message": "Successfully logged out"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error during logout",
        )

""
Descope authentication service for GreenOps Copilot
"""
import os
from typing import Optional, Dict, Any
from descope import DescopeClient, AuthException
from ..config import settings

# Global Descope client instance
_descope_client = None

def get_descope_client() -> DescopeClient:
    """Get or create a Descope client instance"""
    global _descope_client
    
    if _descope_client is None:
        project_id = settings.DESCOPE_PROJECT_ID
        management_key = settings.DESCOPE_MANAGEMENT_KEY
        
        if not project_id:
            raise ValueError("DESCOPE_PROJECT_ID environment variable is not set")
            
        _descope_client = DescopeClient(project_id=project_id, management_key=management_key)
    
    return _descope_client

async def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify a JWT token with Descope"""
    if not token:
        return None
        
    try:
        descope_client = get_descope_client()
        jwt_response = descope_client.validate_session(token)
        return jwt_response
    except AuthException as e:
        return None

async def get_user_info(token: str) -> Optional[Dict[str, Any]]:
    """Get user information from a valid token"""
    jwt_response = await verify_token(token)
    if not jwt_response:
        return None
        
    return jwt_response.get("user", {})

async def exchange_code_for_token(code: str, redirect_uri: str) -> Optional[Dict[str, Any]]:
    """Exchange an authorization code for tokens"""
    try:
        descope_client = get_descope_client()
        tokens = descope_client.exchange_access_key_code_for_session(code, redirect_uri)
        return tokens
    except AuthException as e:
        return None

async def refresh_token(refresh_token: str) -> Optional[Dict[str, Any]]:
    """Refresh an access token using a refresh token"""
    try:
        descope_client = get_descope_client()
        tokens = descope_client.refresh_session(refresh_token)
        return tokens
    except AuthException as e:
        return None

async def logout(token: str) -> bool:
    """Log out a user by invalidating their token"""
    try:
        descope_client = get_descope_client()
        descope_client.logout(token)
        return True
    except AuthException as e:
        return False

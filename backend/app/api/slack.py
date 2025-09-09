"""
Slack API endpoints for GreenOps Copilot
"""
import os
import json
import logging
from typing import Dict, Any, Optional
from fastapi import APIRouter, Request, Response, Depends, HTTPException, status
from fastapi.security import OAuth2AuthorizationCodeBearer

from ..services.slack import SlackService
from ..services.descope import get_user_info
from ..models.user import User
from ..config import settings

router = APIRouter()
oauth2_scheme = OAuth2AuthorizationCodeBearer(
    authorizationUrl="https://slack.com/oauth/v2/authorize",
    tokenUrl="https://slack.com/api/oauth.v2.access"
)

logger = logging.getLogger(__name__)

# Slack OAuth2 configuration
SLACK_CLIENT_ID = settings.SLACK_CLIENT_ID
SLACK_CLIENT_SECRET = settings.SLACK_CLIENT_SECRET
SLACK_REDIRECT_URI = settings.SLACK_REDIRECT_URI
SLACK_SIGNING_SECRET = settings.SLACK_SIGNING_SECRET

# In-memory store for OAuth state (in production, use a database)
oauth_states = {}

@router.post("/events")
async def slack_events(request: Request):
    """Handle Slack Events API requests"""
    try:
        # Parse the request body
        body = await request.body()
        payload = await request.json()
        
        # Verify the request is from Slack
        slack_service = SlackService(signing_secret=SLACK_SIGNING_SECRET)
        
        # For URL verification during Slack app setup
        if payload.get("type") == "url_verification":
            return {"challenge": payload.get("challenge")}
        
        # Verify the request signature
        timestamp = request.headers.get("X-Slack-Request-Timestamp", "")
        signature = request.headers.get("X-Slack-Signature", "")
        
        if not slack_service.verify_request(body, timestamp, signature):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid request signature"
            )
        
        # Handle the event
        event = payload.get("event", {})
        event_type = event.get("type")
        
        # Acknowledge the event immediately
        if event_type:
            return {"status": "ok"}
        
        return {"status": "no_event_type"}
        
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON payload"
        )
    except Exception as e:
        logger.error(f"Error handling Slack event: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing request"
        )

@router.post("/interactive")
async def slack_interactive(request: Request):
    """Handle Slack interactive components (buttons, modals, etc.)"""
    try:
        # Parse the form data
        form_data = await request.form()
        payload = json.loads(form_data.get("payload"))
        
        # Verify the request is from Slack
        slack_service = SlackService(signing_secret=SLACK_SIGNING_SECRET)
        
        # Handle the interaction
        response = await slack_service.handle_interaction(payload)
        
        # Return the response
        return Response(
            content=json.dumps(response),
            media_type="application/json"
        )
        
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON payload"
        )
    except Exception as e:
        logger.error(f"Error handling Slack interaction: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing request"
        )

@router.get("/install")
async def slack_install(redirect_uri: str):
    """Initiate Slack OAuth flow"""
    # Generate a random state parameter for CSRF protection
    import secrets
    state = secrets.token_urlsafe(16)
    oauth_states[state] = {"redirect_uri": redirect_uri}
    
    # Build the Slack OAuth URL
    scopes = [
        "channels:read",
        "chat:write",
        "commands",
        "incoming-webhook",
        "workflow.steps:execute"
    ]
    
    auth_url = (
        "https://slack.com/oauth/v2/authorize?"
        f"client_id={SLACK_CLIENT_ID}"
        f"&scope={','.join(scopes)}"
        f"&state={state}"
        "&user_scope=channels:history,channels:read,chat:write,commands,files:read,groups:history,groups:read,im:history,im:read,mpim:history,mpim:read"
    )
    
    return {"auth_url": auth_url}

@router.get("/oauth/callback")
async def slack_oauth_callback(
    code: str,
    state: str,
    error: Optional[str] = None,
    error_description: Optional[str] = None
):
    """Handle Slack OAuth callback"""
    try:
        if error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"OAuth error: {error_description or error}"
            )
        
        # Verify the state parameter
        if state not in oauth_states:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid state parameter"
            )
        
        redirect_uri = oauth_states[state]["redirect_uri"]
        
        # Exchange the authorization code for an access token
        token_url = "https://slack.com/api/oauth.v2.access"
        data = {
            "client_id": SLACK_CLIENT_ID,
            "client_secret": SLACK_CLIENT_SECRET,
            "code": code,
            "redirect_uri": f"{settings.API_BASE_URL}/api/v1/slack/oauth/callback"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(token_url, data=data)
            token_data = response.json()
            
            if not token_data.get("ok", False):
                error = token_data.get("error", "Unknown error")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Failed to get access token: {error}"
                )
            
            # Store the access token and bot token (in production, use a database)
            access_token = token_data.get("authed_user", {}).get("access_token")
            bot_token = token_data.get("access_token")
            team_id = token_data.get("team", {}).get("id")
            user_id = token_data.get("authed_user", {}).get("id")
            
            # Here you would typically store these tokens in your database
            # and associate them with the user's account
            
            # Clean up the state
            oauth_states.pop(state, None)
            
            # Redirect back to the frontend with the tokens
            return {
                "access_token": access_token,
                "bot_token": bot_token,
                "team_id": team_id,
                "user_id": user_id
            }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in Slack OAuth callback: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="OAuth callback failed"
        )

@router.post("/notify/optimization")
async def notify_optimization(
    channel: str,
    repo_name: str,
    repo_url: str,
    optimizations: List[Dict[str, Any]],
    pr_url: str = None,
    slack_service: SlackService = Depends(lambda: SlackService())
):
    """Send an optimization report to a Slack channel"""
    try:
        result = await slack_service.post_optimization_report(
            channel=channel,
            repo_name=repo_name,
            repo_url=repo_url,
            optimizations=optimizations,
            pr_url=pr_url
        )
        
        if not result.get("ok", False):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("error", "Failed to send notification")
            )
        
        return {"success": True, "ts": result.get("ts")}
    
    except Exception as e:
        logger.error(f"Error sending optimization notification: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send notification"
        )

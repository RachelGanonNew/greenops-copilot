"""
Slack service for GreenOps Copilot
"""
import os
import json
import hmac
import hashlib
import logging
from typing import Dict, List, Optional, Any
import httpx
from datetime import datetime

from ..config import settings

logger = logging.getLogger(__name__)

class SlackService:
    """Service for interacting with the Slack API"""
    
    def __init__(self, bot_token: str = None, signing_secret: str = None):
        self.bot_token = bot_token or settings.SLACK_BOT_TOKEN
        self.signing_secret = signing_secret or settings.SLACK_SIGNING_SECRET
        self.base_url = "https://slack.com/api"
        self.headers = {
            "Authorization": f"Bearer {self.bot_token}",
            "Content-Type": "application/json; charset=utf-8"
        }
    
    def verify_request(self, request_body: bytes, timestamp: str, signature: str) -> bool:
        """Verify that the request is coming from Slack"""
        if not self.signing_secret:
            logger.warning("No Slack signing secret configured, skipping verification")
            return True
        
        # Format: v0:timestamp:body
        sig_basestring = f"v0:{timestamp}:{request_body.decode('utf-8')}"
        
        # Create HMAC SHA-256 hash
        my_signature = 'v0=' + hmac.new(
            self.signing_secret.encode('utf-8'),
            sig_basestring.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        # Compare signatures
        return hmac.compare_digest(my_signature, signature)
    
    async def post_message(
        self,
        channel: str,
        text: str = None,
        blocks: List[Dict] = None,
        thread_ts: str = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Post a message to a Slack channel"""
        url = f"{self.base_url}/chat.postMessage"
        
        payload = {
            "channel": channel,
            **kwargs
        }
        
        if text:
            payload["text"] = text
        
        if blocks:
            payload["blocks"] = blocks
        
        if thread_ts:
            payload["thread_ts"] = thread_ts
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                headers=self.headers,
                json=payload
            )
            
            if response.status_code != 200:
                logger.error(f"Failed to post message: {response.text}")
                return {"ok": False, "error": "Failed to post message"}
            
            return response.json()
    
    async def update_message(
        self,
        channel: str,
        ts: str,
        text: str = None,
        blocks: List[Dict] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Update an existing message in Slack"""
        url = f"{self.base_url}/chat.update"
        
        payload = {
            "channel": channel,
            "ts": ts,
            **kwargs
        }
        
        if text:
            payload["text"] = text
        
        if blocks:
            payload["blocks"] = blocks
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                headers=self.headers,
                json=payload
            )
            
            if response.status_code != 200:
                logger.error(f"Failed to update message: {response.text}")
                return {"ok": False, "error": "Failed to update message"}
            
            return response.json()
    
    async def open_modal(
        self,
        trigger_id: str,
        view: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Open a modal in Slack"""
        url = f"{self.base_url}/views.open"
        
        payload = {
            "trigger_id": trigger_id,
            "view": view
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                headers=self.headers,
                json=payload
            )
            
            if response.status_code != 200:
                logger.error(f"Failed to open modal: {response.text}")
                return {"ok": False, "error": "Failed to open modal"}
            
            return response.json()
    
    async def post_optimization_report(
        self,
        channel: str,
        repo_name: str,
        repo_url: str,
        optimizations: List[Dict[str, Any]],
        pr_url: str = None
    ) -> Dict[str, Any]:
        """Post an optimization report to Slack"""
        # Create blocks for the message
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"🚀 GreenOps Optimization Report: {repo_name}",
                    "emoji": True
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"I've analyzed *<{repo_url}|{repo_name}>* and found some optimization opportunities!"
                }
            },
            {
                "type": "divider"
            }
        ]
        
        # Add a section for each optimization
        for opt in optimizations:
            status_emoji = "✅" if opt.get("success") else "❌"
            blocks.extend([
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*{opt.get('type', 'Optimization').title()}* {status_emoji}\n{opt.get('message', '')}"
                    }
                }
            ])
        
        # Add PR info if available
        if pr_url:
            blocks.extend([
                {
                    "type": "divider"
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"📝 *Pull Request Created*\n<{pr_url}|View and merge the changes>"
                    }
                }
            ])
        
        # Add action buttons
        if pr_url:
            blocks.append({
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "Approve & Merge PR",
                            "emoji": True
                        },
                        "style": "primary",
                        "value": "approve_merge",
                        "action_id": "approve_merge_pr"
                    },
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "View PR",
                            "emoji": True
                        },
                        "url": pr_url,
                        "action_id": "view_pr"
                    },
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "Dismiss",
                            "emoji": True
                        },
                        "style": "danger",
                        "value": "dismiss",
                        "action_id": "dismiss_message"
                    }
                ]
            })
        
        # Post the message
        return await self.post_message(
            channel=channel,
            text=f"GreenOps Optimization Report for {repo_name}",
            blocks=blocks
        )
    
    async def handle_interaction(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle Slack interactive messages and actions"""
        if payload.get("type") == "block_actions":
            # Handle button clicks
            for action in payload.get("actions", []):
                action_id = action.get("action_id")
                
                if action_id == "approve_merge_pr":
                    # Handle PR approval and merge
                    # This would typically call the GitHub API to merge the PR
                    return {
                        "response_type": "ephemeral",
                        "text": "Approving and merging PR..."
                    }
                
                elif action_id == "dismiss_message":
                    # Delete the message
                    if "response_url" in payload:
                        await self.delete_message(payload["response_url"])
                    return {"response_type": "ephemeral", "delete_original": True}
        
        # Default response for unhandled interactions
        return {"response_type": "ephemeral", "text": "Processing your request..."}
    
    async def delete_message(self, response_url: str) -> bool:
        """Delete a message using the response URL"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                response_url,
                json={"delete_original": "true"}
            )
            return response.status_code == 200

"""
Webhook endpoints for GreenOps Copilot
"""
import logging
import hmac
import hashlib
from typing import Dict, Any, Optional
from fastapi import APIRouter, Request, HTTPException, status, Depends, Body

from ..services.github import GitHubService
from ..services.slack import SlackService
from ..config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

async def verify_github_webhook(request: Request) -> Dict[str, Any]:
    """Verify GitHub webhook signature"""
    signature = request.headers.get("X-Hub-Signature-256", "")
    if not signature:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Hub-Signature-256 header"
        )
    
    # Get the raw body
    body = await request.body()
    
    # Verify the signature
    secret = settings.GITHUB_WEBHOOK_SECRET.encode()
    if not secret:
        logger.warning("No GITHUB_WEBHOOK_SECRET configured, skipping signature verification")
        return {}
    
    expected_signature = "sha256=" + hmac.new(
        secret, 
        body, 
        hashlib.sha256
    ).hexdigest()
    
    if not hmac.compare_digest(signature, expected_signature):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid signature"
        )
    
    return {}

@router.post("/github")
async def github_webhook(
    request: Request,
    payload: Dict[str, Any] = Body(...)
) -> Dict[str, str]:
    """
    Handle GitHub webhook events
    
    This endpoint receives events from GitHub and processes them to trigger
    analysis, notifications, and other automated actions.
    """
    try:
        # Verify the webhook signature
        await verify_github_webhook(request)
        
        event_type = request.headers.get("X-GitHub-Event")
        delivery_id = request.headers.get("X-GitHub-Delivery")
        
        logger.info(f"Received GitHub webhook: {event_type} (delivery: {delivery_id})")
        
        # Handle different event types
        if event_type == "push":
            # Handle push event
            await handle_push_event(payload)
            
        elif event_type == "pull_request":
            # Handle pull request event
            await handle_pull_request_event(payload)
            
        elif event_type == "workflow_run":
            # Handle workflow run event
            await handle_workflow_run_event(payload)
            
        elif event_type == "installation" and payload.get("action") == "created":
            # Handle GitHub App installation
            await handle_installation_created(payload)
            
        elif event_type == "installation_repositories" and payload.get("action") == "added":
            # Handle repository added to installation
            await handle_repositories_added(payload)
        
        return {"status": "ok"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing GitHub webhook: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing webhook"
        )

async def handle_push_event(payload: Dict[str, Any]) -> None:
    """Handle GitHub push event"""
    try:
        # Extract repository information
        repo = payload.get("repository", {})
        repo_name = repo.get("full_name")
        repo_url = repo.get("html_url")
        default_branch = repo.get("default_branch", "main")
        
        # Only analyze pushes to the default branch
        ref = payload.get("ref", "")
        if not ref.endswith(f"{default_branch}"):
            logger.info(f"Skipping push to non-default branch: {ref}")
            return
        
        logger.info(f"Analyzing push to {repo_name} on {ref}")
        
        # Here you would typically:
        # 1. Trigger a repository analysis
        # 2. Generate a report
        # 3. Post the report to Slack if configured
        # 4. Create a PR with optimizations if needed
        
        # For now, we'll just log the event
        logger.info(f"Push to {repo_name} on {ref} - {len(payload.get('commits', []))} commits")
        
    except Exception as e:
        logger.error(f"Error handling push event: {str(e)}", exc_info=True)
        raise

async def handle_pull_request_event(payload: Dict[str, Any]) -> None:
    """Handle GitHub pull request event"""
    try:
        action = payload.get("action")
        pr = payload.get("pull_request", {})
        repo = payload.get("repository", {})
        
        repo_name = repo.get("full_name")
        pr_number = pr.get("number")
        pr_url = pr.get("html_url")
        pr_title = pr.get("title", "")
        
        logger.info(f"PR #{pr_number} {action}: {pr_title} in {repo_name}")
        
        # Handle different PR actions
        if action == "opened" or action == "reopened" or action == "synchronize":
            # Check if this is a GreenOps PR
            if pr_title.startswith("🚀 GreenOps:"):
                logger.info(f"Skipping analysis for GreenOps PR #{pr_number}")
                return
                
            # Here you would typically:
            # 1. Analyze the PR for optimization opportunities
            # 2. Post a review comment with suggestions
            # 3. Optionally, create a new PR with optimizations
            
            logger.info(f"Analyzing PR #{pr_number} in {repo_name}")
            
    except Exception as e:
        logger.error(f"Error handling PR event: {str(e)}", exc_info=True)
        raise

async def handle_workflow_run_event(payload: Dict[str, Any]) -> None:
    """Handle GitHub workflow run event"""
    try:
        action = payload.get("action")
        workflow_run = payload.get("workflow_run", {})
        workflow = workflow_run.get("workflow", {})
        repo = payload.get("repository", {})
        
        repo_name = repo.get("full_name")
        workflow_name = workflow.get("name", "unknown")
        run_id = workflow_run.get("id")
        status = workflow_run.get("status")
        conclusion = workflow_run.get("conclusion")
        
        logger.info(
            f"Workflow run {run_id} for {workflow_name} in {repo_name}: "
            f"{action} (status: {status}, conclusion: {conclusion})"
        )
        
        # Here you would typically:
        # 1. Analyze the workflow run for inefficiencies
        # 2. Track metrics about workflow duration and success rate
        # 3. Notify about failures or performance regressions
        
    except Exception as e:
        logger.error(f"Error handling workflow run event: {str(e)}", exc_info=True)
        raise

async def handle_installation_created(payload: Dict[str, Any]) -> None:
    """Handle GitHub App installation"""
    try:
        installation = payload.get("installation", {})
        installation_id = installation.get("id")
        account = installation.get("account", {})
        account_type = account.get("type")  # 'User' or 'Organization'
        account_name = account.get("login")
        
        logger.info(
            f"GitHub App installed for {account_type.lower()} {account_name} "
            f"(installation_id: {installation_id})"
        )
        
        # Here you would typically:
        # 1. Store the installation ID in your database
        # 2. Sync the repositories that were installed with the app
        # 3. Send a welcome message or perform initial setup
        
    except Exception as e:
        logger.error(f"Error handling installation created event: {str(e)}", exc_info=True)
        raise

async def handle_repositories_added(payload: Dict[str, Any]) -> None:
    """Handle repositories added to GitHub App installation"""
    try:
        installation = payload.get("installation", {})
        installation_id = installation.get("id")
        repos_added = payload.get("repositories_added", [])
        
        logger.info(
            f"Repositories added to installation {installation_id}: "
            f"{len(repos_added)} repositories"
        )
        
        # Here you would typically:
        # 1. Store the repositories in your database
        # 2. Perform initial analysis on each repository
        # 3. Notify the user about the added repositories
        
        for repo in repos_added:
            repo_name = repo.get("full_name")
            logger.info(f"Added repository: {repo_name}")
            
    except Exception as e:
        logger.error(f"Error handling repositories added event: {str(e)}", exc_info=True)
        raise

@router.post("/slack/interactive")
async def slack_interactive_endpoint(
    request: Request,
    payload: Dict[str, Any] = Body(...)
) -> Dict[str, Any]:
    """
    Handle Slack interactive components (buttons, modals, etc.)
    
    This endpoint receives interactions from Slack interactive components
    and processes them accordingly.
    """
    try:
        # Verify the request is from Slack
        slack_service = SlackService(signing_secret=settings.SLACK_SIGNING_SECRET)
        
        # For URL verification during Slack app setup
        if payload.get("type") == "url_verification":
            return {"challenge": payload.get("challenge")}
        
        # Verify the request signature
        timestamp = request.headers.get("X-Slack-Request-Timestamp", "")
        signature = request.headers.get("X-Slack-Signature", "")
        
        # Get the raw body for signature verification
        body_bytes = await request.body()
        
        if not slack_service.verify_request(body_bytes, timestamp, signature):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid request signature"
            )
        
        # Handle the interaction
        if payload.get("type") == "block_actions":
            # Handle button clicks, select menus, etc.
            return await handle_block_actions(payload)
            
        elif payload.get("type") == "view_submission":
            # Handle modal form submissions
            return await handle_view_submission(payload)
            
        elif payload.get("type") == "shortcut":
            # Handle global shortcuts
            return await handle_shortcut(payload)
            
        return {"status": "ok"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error handling Slack interaction: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing interaction"
        )

async def handle_block_actions(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Handle Slack block actions (button clicks, etc.)"""
    try:
        actions = payload.get("actions", [])
        if not actions:
            return {"response_type": "ephemeral", "text": "No actions provided"}
        
        action = actions[0]  # For simplicity, handle the first action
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
            return {
                "response_type": "ephemeral",
                "delete_original": True
            }
            
        return {"response_type": "ephemeral", "text": "Action processed"}
        
    except Exception as e:
        logger.error(f"Error handling block action: {str(e)}", exc_info=True)
        return {
            "response_type": "ephemeral",
            "text": "Error processing your request. Please try again later."
        }

async def handle_view_submission(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Handle Slack view submissions (modal forms)"""
    try:
        view = payload.get("view", {})
        callback_id = view.get("callback_id")
        
        if callback_id == "configure_repo_modal":
            # Handle repository configuration form submission
            values = view.get("state", {}).get("values", {})
            repo_url = values.get("repo_url", {}).get("value")
            
            # Here you would typically:
            # 1. Parse the repository URL to get owner/repo
            # 2. Save the configuration
            # 3. Start the analysis
            
            return {
                "response_action": "update",
                "view": {
                    "type": "modal",
                    "title": {"type": "plain_text", "text": "Configuration Saved"},
                    "close": {"type": "plain_text", "text": "Close"},
                    "blocks": [
                        {
                            "type": "section",
                            "text": {
                                "type": "mrkdwn",
                                "text": f"✅ Successfully configured analysis for {repo_url}"
                            }
                        }
                    ]
                }
            }
            
        return {}
        
    except Exception as e:
        logger.error(f"Error handling view submission: {str(e)}", exc_info=True)
        return {
            "response_action": "errors",
            "errors": {
                "repo_url": "An error occurred while processing your request."
            }
        }

async def handle_shortcut(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Handle Slack global shortcuts"""
    try:
        callback_id = payload.get("callback_id")
        
        if callback_id == "analyze_repo":
            # Open a modal to configure repository analysis
            return {
                "response_action": "push",
                "view": {
                    "type": "modal",
                    "callback_id": "configure_repo_modal",
                    "title": {"type": "plain_text", "text": "Analyze Repository"},
                    "submit": {"type": "plain_text", "text": "Analyze"},
                    "close": {"type": "plain_text", "text": "Cancel"},
                    "blocks": [
                        {
                            "type": "input",
                            "block_id": "repo_url_block",
                            "element": {
                                "type": "plain_text_input",
                                "action_id": "repo_url",
                                "placeholder": {
                                    "type": "plain_text",
                                    "text": "https://github.com/owner/repo"
                                }
                            },
                            "label": {
                                "type": "plain_text",
                                "text": "GitHub Repository URL"
                            }
                        }
                    ]
                }
            }
            
        return {}
        
    except Exception as e:
        logger.error(f"Error handling shortcut: {str(e)}", exc_info=True)
        raise

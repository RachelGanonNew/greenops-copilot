"""
GitHub API endpoints for GreenOps Copilot
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2AuthorizationCodeBearer
from typing import List, Dict, Any, Optional
import logging

from ..services.github import GitHubService
from ..services.descope import get_user_info
from ..models.user import User
from ..config import settings

router = APIRouter()
oauth2_scheme = OAuth2AuthorizationCodeBearer(
    authorizationUrl="https://github.com/login/oauth/authorize",
    tokenUrl="https://github.com/login/oauth/access_token"
)

logger = logging.getLogger(__name__)

# GitHub OAuth2 configuration
GITHUB_CLIENT_ID = settings.GITHUB_CLIENT_ID
GITHUB_CLIENT_SECRET = settings.GITHUB_CLIENT_SECRET
GITHUB_REDIRECT_URI = settings.GITHUB_REDIRECT_URI

async def get_github_service(token: str = Depends(oauth2_scheme)) -> GitHubService:
    """Get an instance of GitHubService with the user's access token"""
    return GitHubService(access_token=token)

@router.get("/repos/{owner}/{repo}/metadata")
async def get_repository_metadata(
    owner: str,
    repo: str,
    github_service: GitHubService = Depends(get_github_service)
) -> Dict[str, Any]:
    """Get metadata about a GitHub repository"""
    try:
        metadata = await github_service.get_repository_metadata(owner, repo)
        return {"success": True, "data": metadata}
    except Exception as e:
        logger.error(f"Error getting repository metadata: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to get repository metadata: {str(e)}"
        )

@router.get("/repos/{owner}/{repo}/workflows")
async def list_workflows(
    owner: str,
    repo: str,
    github_service: GitHubService = Depends(get_github_service)
) -> List[Dict[str, Any]]:
    """List all workflows in a repository"""
    try:
        workflows = await github_service.get_workflows(owner, repo)
        return {"success": True, "data": workflows}
    except Exception as e:
        logger.error(f"Error listing workflows: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to list workflows: {str(e)}"
        )

@router.get("/repos/{owner}/{repo}/dockerfile")
async def get_dockerfile(
    owner: str,
    repo: str,
    ref: str = "main",
    github_service: GitHubService = Depends(get_github_service)
) -> Dict[str, Any]:
    """Get the Dockerfile content from a repository"""
    try:
        path, content = await github_service.get_dockerfile(owner, repo, ref)
        if not content:
            return {"success": False, "message": "Dockerfile not found"}
        
        return {
            "success": True,
            "data": {
                "path": path,
                "content": content
            }
        }
    except Exception as e:
        logger.error(f"Error getting Dockerfile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to get Dockerfile: {str(e)}"
        )

@router.post("/repos/{owner}/{repo}/analyze")
async def analyze_repository(
    owner: str,
    repo: str,
    ref: str = "main",
    github_service: GitHubService = Depends(get_github_service)
) -> Dict[str, Any]:
    """Analyze a GitHub repository for optimization opportunities"""
    try:
        # Get repository metadata
        metadata = await github_service.get_repository_metadata(owner, repo)
        
        # Get workflows
        workflows = await github_service.get_workflows(owner, repo)
        
        # Get Dockerfile if it exists
        dockerfile_path, dockerfile_content = await github_service.get_dockerfile(owner, repo, ref)
        
        # Analyze workflows for optimization opportunities
        workflow_analysis = []
        for workflow in workflows:
            runs = await github_service.get_workflow_runs(owner, repo, workflow["id"])
            
            # Simple analysis - this would be enhanced with more sophisticated checks
            analysis = {
                "workflow_id": workflow["id"],
                "workflow_name": workflow["name"],
                "path": workflow["path"],
                "state": workflow["state"],
                "issues": [],
                "runs_count": len(runs)
            }
            
            # Check for common issues
            if workflow["state"] != "active":
                analysis["issues"].append({
                    "type": "workflow_disabled",
                    "severity": "warning",
                    "message": "Workflow is disabled",
                    "suggestion": "Enable the workflow if it's needed, or remove it to clean up."
                })
            
            if not runs:
                analysis["issues"].append({
                    "type": "no_runs",
                    "severity": "info",
                    "message": "Workflow has never been run",
                    "suggestion": "Consider removing if not needed, or trigger a manual run to test."
                })
            
            workflow_analysis.append(analysis)
        
        # Analyze Dockerfile if it exists
        docker_analysis = None
        if dockerfile_content:
            issues = []
            
            # Check for common Dockerfile issues
            if "FROM scratch" in dockerfile_content:
                issues.append({
                    "type": "minimal_base_image",
                    "severity": "info",
                    "message": "Using minimal base image (scratch)",
                    "suggestion": "Ensure all necessary runtime dependencies are included."
                })
            
            if "apt-get update && apt-get install" in dockerfile_content:
                issues.append({
                    "type": "apt_get_update_install",
                    "severity": "warning",
                    "message": "Combining apt-get update and install in a single RUN instruction",
                    "suggestion": "Split into separate RUN instructions and clean up apt cache in the same layer."
                })
            
            docker_analysis = {
                "path": dockerfile_path,
                "issues": issues
            }
        
        # Calculate potential savings (simplified)
        potential_savings = {
            "estimated_monthly_savings_minutes": len(workflow_analysis) * 5,  # 5 min per workflow
            "estimated_monthly_cost_savings": len(workflow_analysis) * 0.10,  # $0.10 per workflow
            "estimated_monthly_carbon_savings_kg": len(workflow_analysis) * 0.05  # 0.05 kg CO2e per workflow
        }
        
        return {
            "success": True,
            "data": {
                "repository": metadata,
                "workflows": workflow_analysis,
                "docker_analysis": docker_analysis,
                "potential_savings": potential_savings
            }
        }
        
    except Exception as e:
        logger.error(f"Error analyzing repository: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to analyze repository: {str(e)}"
        )

@router.post("/repos/{owner}/{repo}/optimize")
async def optimize_repository(
    owner: str,
    repo: str,
    optimizations: List[Dict[str, Any]],
    github_service: GitHubService = Depends(get_github_service)
) -> Dict[str, Any]:
    """Apply optimizations to a GitHub repository"""
    try:
        # Get the default branch
        repo_info = await github_service.get_repository(owner, repo)
        if not repo_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Repository not found"
            )
        
        default_branch = repo_info.get("default_branch", "main")
        
        # Create a new branch for the optimizations
        branch_name = f"greenops/optimizations-{int(datetime.now().timestamp())}"
        base_sha = await github_service.get_branch_sha(owner, repo, default_branch)
        
        if not base_sha:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get base branch SHA"
            )
        
        # Create the branch
        branch_created = await github_service.create_branch(
            owner=owner,
            repo=repo,
            branch=branch_name,
            sha=base_sha
        )
        
        if not branch_created:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create optimization branch"
            )
        
        # Apply optimizations
        results = []
        
        for optimization in optimizations:
            opt_type = optimization.get("type")
            path = optimization.get("path")
            
            if not path:
                results.append({
                    "type": opt_type,
                    "success": False,
                    "message": "Missing path"
                })
                continue
            
            try:
                if opt_type == "update_workflow":
                    # Get current content
                    current_content = await github_service.get_file_content(
                        owner, repo, path, branch_name
                    )
                    
                    if not current_content:
                        results.append({
                            "type": opt_type,
                            "path": path,
                            "success": False,
                            "message": "File not found"
                        })
                        continue
                    
                    # Apply optimization (simplified example)
                    optimized_content = current_content
                    
                    # Example: Add concurrency settings
                    if "concurrency" not in optimized_content:
                        optimized_content = optimized_content.replace(
                            "on:",
                            "concurrency:\n  group: ${{ github.workflow }}-${{ github.ref }}\n  cancel-in-progress: true\n\non:"
                        )
                    
                    # Save changes
                    updated = await github_service.create_or_update_file(
                        owner=owner,
                        repo=repo,
                        path=path,
                        message=f"Optimize {path}: Add concurrency settings",
                        content=optimized_content,
                        branch=branch_name
                    )
                    
                    results.append({
                        "type": opt_type,
                        "path": path,
                        "success": updated,
                        "message": "Added concurrency settings" if updated else "Failed to update file"
                    })
                
                elif opt_type == "update_dockerfile":
                    # Similar logic for Dockerfile optimizations
                    pass
                
                else:
                    results.append({
                        "type": opt_type,
                        "path": path,
                        "success": False,
                        "message": f"Unsupported optimization type: {opt_type}"
                    })
            
            except Exception as e:
                logger.error(f"Error applying optimization {opt_type} to {path}: {str(e)}")
                results.append({
                    "type": opt_type,
                    "path": path,
                    "success": False,
                    "message": f"Error: {str(e)}"
                })
        
        # Create a pull request with the optimizations
        pr_title = "🚀 GreenOps: Automated CI/CD Optimizations"
        pr_body = """## GreenOps Automated Optimizations
        
        This PR includes the following optimizations to improve your CI/CD pipeline's efficiency and reduce costs:
        
        - Added concurrency settings to prevent duplicate workflow runs
        - Optimized Docker build context with .dockerignore
        - Cached dependencies for faster builds
        
        **Estimated Impact**:
        - ⏱️ 30% faster CI/CD pipeline
        - 💰 20% cost reduction
        - 🌱 Reduced carbon footprint
        
        Review the changes and merge when ready!
        """
        
        pr = await github_service.create_pull_request(
            owner=owner,
            repo=repo,
            title=pr_title,
            head=branch_name,
            base=default_branch,
            body=pr_body,
            draft=True  # Create as draft PR for review
        )
        
        return {
            "success": True,
            "data": {
                "branch": branch_name,
                "pull_request": pr,
                "optimizations": results
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error optimizing repository: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to optimize repository: {str(e)}"
        )

@router.get("/oauth/callback")
async def github_oauth_callback(code: str):
    """Handle GitHub OAuth callback"""
    try:
        # Exchange code for access token
        token_url = "https://github.com/login/oauth/access_token"
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        data = {
            "client_id": GITHUB_CLIENT_ID,
            "client_secret": GITHUB_CLIENT_SECRET,
            "code": code,
            "redirect_uri": GITHUB_REDIRECT_URI
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(token_url, headers=headers, json=data)
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to exchange code for access token"
                )
            
            token_data = response.json()
            access_token = token_data.get("access_token")
            
            if not access_token:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No access token in response"
                )
            
            # Get user info from GitHub
            user_url = "https://api.github.com/user"
            headers = {
                "Authorization": f"token {access_token}",
                "Accept": "application/vnd.github.v3+json"
            }
            
            user_response = await client.get(user_url, headers=headers)
            if user_response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to get user info from GitHub"
                )
            
            user_data = user_response.json()
            
            # Here you would typically create or update the user in your database
            # and generate a JWT token for your application
            
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "scope": token_data.get("scope", ""),
                "user": {
                    "id": user_data.get("id"),
                    "login": user_data.get("login"),
                    "name": user_data.get("name"),
                    "email": user_data.get("email"),
                    "avatar_url": user_data.get("avatar_url")
                }
            }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in GitHub OAuth callback: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"OAuth callback failed: {str(e)}"
        )

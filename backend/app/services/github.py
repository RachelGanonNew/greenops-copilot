""
GitHub service for GreenOps Copilot
"""
import os
import base64
import logging
from typing import Dict, List, Optional, Any, Tuple
import httpx
from datetime import datetime

from ..config import settings

logger = logging.getLogger(__name__)

class GitHubService:
    """Service for interacting with the GitHub API"""
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {access_token}",
            "Accept": "application/vnd.github.v3+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
    
    async def get_repository(self, owner: str, repo: str) -> Optional[Dict[str, Any]]:
        """Get repository information"""
        url = f"{self.base_url}/repos/{owner}/{repo}"
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            if response.status_code == 200:
                return response.json()
            logger.error(f"Failed to get repository: {response.text}")
            return None
    
    async def get_workflows(self, owner: str, repo: str) -> List[Dict[str, Any]]:
        """Get all workflows for a repository"""
        url = f"{self.base_url}/repos/{owner}/{repo}/actions/workflows"
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                return data.get("workflows", [])
            logger.error(f"Failed to get workflows: {response.text}")
            return []
    
    async def get_workflow_runs(self, owner: str, repo: str, workflow_id: str) -> List[Dict[str, Any]]:
        """Get workflow runs for a specific workflow"""
        url = f"{self.base_url}/repos/{owner}/{repo}/actions/workflows/{workflow_id}/runs"
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                return data.get("workflow_runs", [])
            logger.error(f"Failed to get workflow runs: {response.text}")
            return []
    
    async def get_workflow_usage(self, owner: str, repo: str, run_id: int) -> Optional[Dict[str, Any]]:
        """Get billable time and storage for a workflow run"""
        url = f"{self.base_url}/repos/{owner}/{repo}/actions/runs/{run_id}/timing"
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            if response.status_code == 200:
                return response.json()
            logger.error(f"Failed to get workflow timing: {response.text}")
            return None
    
    async def get_file_content(self, owner: str, repo: str, path: str, ref: str = "main") -> Optional[str]:
        """Get the content of a file from a repository"""
        url = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}?ref={ref}"
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            if response.status_code == 200:
                content = response.json().get("content", "")
                # GitHub API returns base64 encoded content
                return base64.b64decode(content).decode("utf-8")
            logger.error(f"Failed to get file content: {response.text}")
            return None
    
    async def get_dockerfile(self, owner: str, repo: str, ref: str = "main") -> Optional[Tuple[str, str]]:
        """Find and get the content of a Dockerfile in the repository"""
        # Common Dockerfile locations
        possible_paths = ["Dockerfile", "docker/Dockerfile", "dockerfile", "./Dockerfile"]
        
        for path in possible_paths:
            content = await self.get_file_content(owner, repo, path, ref)
            if content:
                return path, content
        return None, None
    
    async def create_pull_request(
        self,
        owner: str,
        repo: str,
        title: str,
        head: str,
        base: str = "main",
        body: str = "",
        draft: bool = False
    ) -> Optional[Dict[str, Any]]:
        """Create a pull request"""
        url = f"{self.base_url}/repos/{owner}/{repo}/pulls"
        data = {
            "title": title,
            "head": head,
            "base": base,
            "body": body,
            "draft": draft
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data, headers=self.headers)
            if response.status_code == 201:
                return response.json()
            logger.error(f"Failed to create PR: {response.text}")
            return None
    
    async def create_branch(
        self,
        owner: str,
        repo: str,
        branch: str,
        sha: str
    ) -> bool:
        """Create a new branch from a commit SHA"""
        url = f"{self.base_url}/repos/{owner}/{repo}/git/refs"
        data = {
            "ref": f"refs/heads/{branch}",
            "sha": sha
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data, headers=self.headers)
            return response.status_code == 201
    
    async def create_or_update_file(
        self,
        owner: str,
        repo: str,
        path: str,
        message: str,
        content: str,
        branch: str,
        sha: str = None
    ) -> bool:
        """Create or update a file in the repository"""
        url = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
        
        # Encode content to base64
        content_bytes = content.encode("utf-8")
        content_encoded = base64.b64encode(content_bytes).decode("utf-8")
        
        data = {
            "message": message,
            "content": content_encoded,
            "branch": branch
        }
        
        if sha:
            data["sha"] = sha
        
        async with httpx.AsyncClient() as client:
            if sha:
                response = await client.put(url, json=data, headers=self.headers)
            else:
                response = await client.put(url, json=data, headers=self.headers)
            
            return response.status_code in (200, 201)
    
    async def get_branch_sha(self, owner: str, repo: str, branch: str = "main") -> Optional[str]:
        """Get the SHA of the latest commit on a branch"""
        url = f"{self.base_url}/repos/{owner}/{repo}/git/ref/heads/{branch}"
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            if response.status_code == 200:
                return response.json()["object"]["sha"]
            logger.error(f"Failed to get branch SHA: {response.text}")
            return None
    
    async def get_repository_metadata(self, owner: str, repo: str) -> Dict[str, Any]:
        """Get metadata about the repository for analysis"""
        # Get repository info
        repo_info = await self.get_repository(owner, repo)
        if not repo_info:
            raise ValueError("Failed to fetch repository information")
        
        # Get default branch
        default_branch = repo_info.get("default_branch", "main")
        
        # Get workflows
        workflows = await self.get_workflows(owner, repo)
        
        # Get Dockerfile if it exists
        dockerfile_path, dockerfile_content = await self.get_dockerfile(owner, repo, default_branch)
        
        return {
            "name": repo_info["name"],
            "full_name": repo_info["full_name"],
            "default_branch": default_branch,
            "workflows": workflows,
            "has_dockerfile": bool(dockerfile_content),
            "dockerfile_path": dockerfile_path,
            "created_at": repo_info["created_at"],
            "updated_at": repo_info["updated_at"],
            "size": repo_info["size"],
            "language": repo_info["language"],
            "topics": repo_info.get("topics", [])
        }

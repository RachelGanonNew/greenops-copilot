"""
Analysis service for GreenOps Copilot
"""
import logging
import re
from typing import Dict, List, Optional, Tuple, Any
import yaml

logger = logging.getLogger(__name__)

class RepositoryAnalyzer:
    """Analyzes GitHub repositories for optimization opportunities"""
    
    def __init__(self):
        self.rules = self._load_rules()
    
    def _load_rules(self) -> Dict[str, Any]:
        """Load analysis rules from configuration"""
        return {
            "github_actions": {
                "missing_cache": {
                    "description": "GitHub Actions workflow is missing caching for dependencies",
                    "severity": "medium",
                    "detect": self._detect_missing_cache,
                    "suggestion": "Add caching for package managers (npm, pip, etc.) using actions/cache"
                },
                "missing_concurrency": {
                    "description": "Workflow is missing concurrency settings",
                    "severity": "low",
                    "detect": self._detect_missing_concurrency,
                    "suggestion": "Add concurrency settings to prevent duplicate workflow runs"
                },
                "runs_on_ubuntu_latest": {
                    "description": "Workflow uses 'ubuntu-latest' which may not be the most efficient runner",
                    "severity": "low",
                    "detect": self._detect_ubuntu_latest,
                    "suggestion": "Consider using a more specific runner version for better performance"
                },
                "missing_artifact_retention": {
                    "description": "Workflow is missing artifact retention settings",
                    "severity": "low",
                    "detect": self._detect_missing_artifact_retention,
                    "suggestion": "Add artifact retention settings to control storage usage"
                },
                "missing_timeout": {
                    "description": "Workflow is missing a timeout setting",
                    "severity": "medium",
                    "detect": self._detect_missing_timeout,
                    "suggestion": "Add a timeout to prevent long-running workflows from consuming excessive resources"
                }
            },
            "docker": {
                "large_base_image": {
                    "description": "Dockerfile uses a large base image",
                    "severity": "high",
                    "detect": self._detect_large_base_image,
                    "suggestion": "Use a smaller base image like alpine or distroless"
                },
                "missing_dockerignore": {
                    "description": "Repository is missing a .dockerignore file",
                    "severity": "medium",
                    "detect": self._detect_missing_dockerignore,
                    "suggestion": "Add a .dockerignore file to reduce build context size"
                },
                "missing_multistage": {
                    "description": "Dockerfile could use multi-stage builds to reduce image size",
                    "severity": "medium",
                    "detect": self._detect_missing_multistage,
                    "suggestion": "Use multi-stage builds to separate build and runtime environments"
                },
                "missing_non_root_user": {
                    "description": "Dockerfile runs as root user",
                    "severity": "high",
                    "detect": self._detect_missing_non_root_user,
                    "suggestion": "Run as non-root user for better security"
                },
                "missing_image_cleanup": {
                    "description": "Dockerfile doesn't clean up package manager caches",
                    "severity": "low",
                    "detect": self._detect_missing_image_cleanup,
                    "suggestion": "Clean up package manager caches to reduce image size"
                }
            },
            "repository": {
                "large_files": {
                    "description": "Repository contains large files that could be in git-lfs",
                    "severity": "low",
                    "detect": self._detect_large_files,
                    "suggestion": "Use git-lfs for large files or add them to .gitignore"
                },
                "missing_github_settings": {
                    "description": "Repository is missing recommended GitHub settings",
                    "severity": "low",
                    "detect": self._detect_missing_github_settings,
                    "suggestion": "Configure branch protection, CODEOWNERS, and other settings"
                }
            }
        }
    
    async def analyze_workflow(self, workflow_content: str, workflow_path: str) -> List[Dict[str, Any]]:
        """Analyze a GitHub Actions workflow file"""
        try:
            workflow = yaml.safe_load(workflow_content)
            if not workflow or not isinstance(workflow, dict):
                return []
            
            issues = []
            
            # Check for each rule in the github_actions category
            for rule_name, rule in self.rules["github_actions"].items():
                try:
                    if rule["detect"](workflow, workflow_path):
                        issues.append({
                            "type": rule_name,
                            "category": "github_actions",
                            "description": rule["description"],
                            "severity": rule["severity"],
                            "suggestion": rule["suggestion"],
                            "file": workflow_path
                        })
                except Exception as e:
                    logger.error(f"Error applying rule {rule_name}: {str(e)}")
            
            return issues
            
        except yaml.YAMLError as e:
            logger.error(f"Error parsing workflow YAML: {str(e)}")
            return [{
                "type": "invalid_yaml",
                "category": "github_actions",
                "description": f"Invalid YAML in workflow file: {str(e)}",
                "severity": "high",
                "suggestion": "Fix the YAML syntax error in the workflow file",
                "file": workflow_path
            }]
    
    async def analyze_dockerfile(self, dockerfile_content: str, dockerfile_path: str) -> List[Dict[str, Any]]:
        """Analyze a Dockerfile"""
        issues = []
        
        # Check for each rule in the docker category
        for rule_name, rule in self.rules["docker"].items():
            try:
                if rule["detect"](dockerfile_content, dockerfile_path):
                    issues.append({
                        "type": rule_name,
                        "category": "docker",
                        "description": rule["description"],
                        "severity": rule["severity"],
                        "suggestion": rule["suggestion"],
                        "file": dockerfile_path
                    })
            except Exception as e:
                logger.error(f"Error applying Docker rule {rule_name}: {str(e)}")
        
        return issues
    
    async def analyze_repository_structure(self, repo_files: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze repository structure and files"""
        issues = []
        
        # Check for each rule in the repository category
        for rule_name, rule in self.rules["repository"].items():
            try:
                if rule["detect"](repo_files):
                    issues.append({
                        "type": rule_name,
                        "category": "repository",
                        "description": rule["description"],
                        "severity": rule["severity"],
                        "suggestion": rule["suggestion"],
                        "file": "/"  # Root of the repository
                    })
            except Exception as e:
                logger.error(f"Error applying repository rule {rule_name}: {str(e)}")
        
        return issues
    
    # GitHub Actions detection methods
    def _detect_missing_cache(self, workflow: Dict, workflow_path: str) -> bool:
        """Detect if workflow is missing caching for dependencies"""
        # Skip if this is a test or documentation workflow
        if any(x in workflow_path.lower() for x in ["test", "docs", "example"]):
            return False
            
        workflow_str = str(workflow).lower()
        
        # Check if any package manager commands are used
        has_package_manager = any(
            x in workflow_str 
            for x in ["npm install", "yarn install", "pip install", "bundle install", "composer install"]
        )
        
        if not has_package_manager:
            return False
            
        # Check if caching is already set up
        return "actions/cache@" not in workflow_str
    
    def _detect_missing_concurrency(self, workflow: Dict, workflow_path: str) -> bool:
        """Detect if workflow is missing concurrency settings"""
        # Skip for workflows that run on schedule
        if "schedule" in workflow.get("on", {}):
            return False
            
        return "concurrency" not in workflow
    
    def _detect_ubuntu_latest(self, workflow: Dict, workflow_path: str) -> bool:
        """Detect if workflow uses ubuntu-latest"""
        workflow_str = str(workflow).lower()
        return "runs-on: ubuntu-latest" in workflow_str
    
    def _detect_missing_artifact_retention(self, workflow: Dict, workflow_path: str) -> bool:
        """Detect if workflow is missing artifact retention settings"""
        # Only check for workflows that upload artifacts
        workflow_str = str(workflow).lower()
        if "actions/upload-artifact@" not in workflow_str:
            return False
            
        return "retention-days" not in workflow_str
    
    def _detect_missing_timeout(self, workflow: Dict, workflow_path: str) -> bool:
        """Detect if workflow is missing a timeout setting"""
        # Only check for workflows that might run for a long time
        workflow_str = str(workflow).lower()
        long_running_keywords = ["test", "build", "deploy", "publish"]
        
        if not any(kw in workflow_path.lower() for kw in long_running_keywords):
            return False
            
        return "timeout-minutes" not in workflow_str
    
    # Docker detection methods
    def _detect_large_base_image(self, dockerfile_content: str, dockerfile_path: str) -> bool:
        """Detect if Dockerfile uses a large base image"""
        large_images = [
            "node:latest", "node:current", "python:latest", "python:slim", 
            "ubuntu:latest", "debian:latest", "centos:latest"
        ]
        
        for line in dockerfile_content.split('\n'):
            line = line.strip()
            if line.upper().startswith("FROM "):
                image = line[5:].strip()
                return any(img in image for img in large_images)
                
        return False
    
    def _detect_missing_dockerignore(self, dockerfile_content: str, dockerfile_path: str) -> bool:
        """Detect if repository is missing a .dockerignore file"""
        # This is a placeholder - the actual check is done in analyze_repository_structure
        return False
    
    def _detect_missing_multistage(self, dockerfile_content: str, dockerfile_path: str) -> bool:
        """Detect if Dockerfile could use multi-stage builds"""
        # Simple check for multiple FROM statements
        return dockerfile_content.upper().count("FROM ") < 2
    
    def _detect_missing_non_root_user(self, dockerfile_content: str, dockerfile_path: str) -> bool:
        """Detect if Dockerfile runs as root user"""
        has_user = "USER " in dockerfile_content.upper()
        has_non_root_user = any(
            line.strip().upper().startswith("USER ") and not line.strip().endswith("root") 
            for line in dockerfile_content.split('\n')
        )
        
        return not has_user or not has_non_root_user
    
    def _detect_missing_image_cleanup(self, dockerfile_content: str, dockerfile_path: str) -> bool:
        """Detect if Dockerfile doesn't clean up package manager caches"""
        # Check for common package managers without cleanup
        package_managers = {
            "apt": "rm -rf /var/lib/apt/lists/*",
            "yum": "yum clean all",
            "apk": "rm -rf /var/cache/apk/*",
            "npm": "npm cache clean --force"
        }
        
        content = dockerfile_content.lower()
        
        for pkg, cleanup_cmd in package_managers.items():
            if pkg in content and cleanup_cmd.lower() not in content:
                return True
                
        return False
    
    # Repository detection methods
    def _detect_large_files(self, repo_files: List[Dict[str, Any]]) -> bool:
        """Detect if repository contains large files"""
        large_file_threshold = 5 * 1024 * 1024  # 5MB
        
        for file_info in repo_files:
            if file_info.get("size", 0) > large_file_threshold:
                return True
                
        return False
    
    def _detect_missing_github_settings(self, repo_files: List[Dict[str, Any]]) -> bool:
        """Detect if repository is missing recommended GitHub settings"""
        recommended_files = [
            ".github/CODEOWNERS",
            ".github/workflows/ci.yml",
            ".github/dependabot.yml",
            ".github/stale.yml",
            ".github/ISSUE_TEMPLATE/bug_report.md",
            ".github/ISSUE_TEMPLATE/feature_request.md"
        ]
        
        existing_files = {file_info["path"] for file_info in repo_files}
        return not all(f in existing_files for f in recommended_files)


class CarbonCalculator:
    """Calculates carbon impact of optimizations"""
    
    @staticmethod
    def calculate_ci_savings(workflow_issues: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate potential CI time and carbon savings"""
        savings = {
            "time_saved_minutes": 0,
            "carbon_saved_kg": 0,
            "cost_saved_usd": 0
        }
        
        # Average carbon intensity of electricity (gCO2/kWh)
        CARBON_INTENSITY = 475  # Global average, source: https://www.iea.org/reports/global-energy-co2-status-report-2019/emissions
        
        # Average power consumption of a GitHub Actions runner (W)
        RUNNER_POWER_WATTS = 10  # Conservative estimate
        
        # Cost per minute of GitHub Actions (USD)
        COST_PER_MINUTE = 0.008  # For GitHub-hosted runners
        
        for issue in workflow_issues:
            # Estimate time saved based on issue type
            time_saved = 0
            
            if issue["type"] == "missing_cache":
                time_saved = 2.0  # minutes per workflow run
            elif issue["type"] == "missing_concurrency":
                time_saved = 1.5  # minutes per workflow run
            elif issue["type"] == "runs_on_ubuntu_latest":
                time_saved = 0.5  # minutes per workflow run
            elif issue["type"] == "missing_artifact_retention":
                time_saved = 0.1  # minutes per workflow run (storage impact)
            elif issue["type"] == "missing_timeout":
                time_saved = 5.0  # minutes per workflow run (prevent hanging)
            
            # Calculate carbon and cost savings
            carbon_saved = (time_saved / 60) * (RUNNER_POWER_WATTS / 1000) * (CARBON_INTENSITY / 1000)  # kg CO2e
            cost_saved = time_saved * COST_PER_MINUTE
            
            savings["time_saved_minutes"] += time_saved
            savings["carbon_saved_kg"] += carbon_saved
            savings["cost_saved_usd"] += cost_saved
        
        return savings
    
    @staticmethod
    def calculate_docker_savings(docker_issues: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate potential Docker image size and carbon savings"""
        savings = {
            "size_saved_mb": 0,
            "carbon_saved_kg": 0,
            "cost_saved_usd": 0
        }
        
        # Average carbon intensity of network transfer (gCO2/GB)
        NETWORK_CARBON_INTENSITY = 4  # gCO2/GB, source: https://www.cloudcarbonfootprint.org/docs/methodology/#network
        
        # Average number of image pulls per day
        AVERAGE_PULLS_PER_DAY = 10
        
        # Cost per GB of network egress ($0.08/GB for most cloud providers)
        COST_PER_GB = 0.08
        
        for issue in docker_issues:
            size_saved = 0
            
            if issue["type"] == "large_base_image":
                size_saved = 200  # MB
            elif issue["type"] == "missing_dockerignore":
                size_saved = 50   # MB
            elif issue["type"] == "missing_multistage":
                size_saved = 150  # MB
            elif issue["type"] == "missing_image_cleanup":
                size_saved = 30   # MB
            
            # Calculate carbon and cost savings
            carbon_saved = (size_saved / 1024) * (NETWORK_CARBON_INTENSITY / 1000) * AVERAGE_PULLS_PER_DAY * 30  # kg CO2e/month
            cost_saved = (size_saved / 1024) * COST_PER_GB * AVERAGE_PULLS_PER_DAY * 30  # $/month
            
            savings["size_saved_mb"] += size_saved
            savings["carbon_saved_kg"] += carbon_saved
            savings["cost_saved_usd"] += cost_saved
        
        return savings
    
    @staticmethod
    def calculate_total_savings(issues: List[Dict[str, Any]]) -> Dict[str, Dict[str, float]]:
        """Calculate total savings across all categories"""
        workflow_issues = [i for i in issues if i["category"] == "github_actions"]
        docker_issues = [i for i in issues if i["category"] == "docker"]
        
        ci_savings = CarbonCalculator.calculate_ci_savings(workflow_issues)
        docker_savings = CarbonCalculator.calculate_docker_savings(docker_issues)
        
        return {
            "ci": ci_savings,
            "docker": docker_savings,
            "total": {
                "time_saved_minutes": ci_savings["time_saved_minutes"],
                "size_saved_mb": docker_savings["size_saved_mb"],
                "carbon_saved_kg": ci_savings["carbon_saved_kg"] + docker_savings["carbon_saved_kg"],
                "cost_saved_usd": ci_savings["cost_saved_usd"] + docker_savings["cost_saved_usd"]
            }
        }

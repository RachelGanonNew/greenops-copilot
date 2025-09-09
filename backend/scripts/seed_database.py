"""
Database seeding script for GreenOps Copilot.

This script populates the database with initial test data for development.
"""
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path

# Add the parent directory to the path so we can import app
sys.path.append(str(Path(__file__).parent.parent))

from app.db.database import SessionLocal, engine
from app.models import (
    User, Repository, RepositoryAnalysis, Optimization,
    Workflow, WorkflowRun, WorkflowAnalysis,
    SlackInstallation, SlackMessage,
    GitHubInstallation, GitHubRepository
)

def create_test_data():
    """Create test data for development."""
    print("🌱 Seeding database with test data...")
    
    db = SessionLocal()
    
    try:
        # Create a test user
        user = User(
            id="test-user-123",
            email="test@example.com",
            name="Test User",
            created_at=datetime.utcnow()
        )
        db.add(user)
        
        # Create a GitHub installation
        github_installation = GitHubInstallation(
            installation_id=12345,
            account_id=98765,
            account_login="test-org",
            account_type="Organization",
            target_type="Organization",
            permissions={
                "actions": "write",
                "contents": "read",
                "metadata": "read",
                "workflows": "write"
            },
            events=["push", "pull_request", "workflow_run"],
            created_at=datetime.utcnow()
        )
        db.add(github_installation)
        
        # Create a test repository
        repo = Repository(
            github_id=123456789,
            name="test-repo",
            full_name="test-org/test-repo",
            description="A test repository for GreenOps Copilot",
            html_url="https://github.com/test-org/test-repo",
            clone_url="https://github.com/test-org/test-repo.git",
            default_branch="main",
            private=False,
            language="Python",
            size=1024,
            stargazers_count=5,
            forks_count=2,
            open_issues_count=3,
            archived=False,
            disabled=False,
            github_installation=github_installation,
            created_at=datetime.utcnow() - timedelta(days=30),
            updated_at=datetime.utcnow() - timedelta(days=1),
            pushed_at=datetime.utcnow() - timedelta(hours=12)
        )
        db.add(repo)
        
        # Create a GitHub repository entry
        github_repo = GitHubRepository(
            repo_id=123456789,
            name="test-repo",
            full_name="test-org/test-repo",
            private=False,
            html_url="https://github.com/test-org/test-repo",
            description="A test repository for GreenOps Copilot",
            default_branch="main",
            language="Python",
            archived=False,
            disabled=False,
            installation=github_installation,
            created_at=datetime.utcnow() - timedelta(days=30),
            updated_at=datetime.utcnow() - timedelta(days=1),
            pushed_at=datetime.utcnow() - timedelta(hours=12)
        )
        db.add(github_repo)
        
        # Create a workflow
        workflow = Workflow(
            workflow_id="1234567",
            node_id="MDEwOkNoZWNrU3VpdGUxMjM0NTY3",
            name="CI",
            path=".github/workflows/ci.yml",
            state="active",
            repository=repo,
            created_at=datetime.utcnow() - timedelta(days=7),
            updated_at=datetime.utcnow() - timedelta(days=1)
        )
        db.add(workflow)
        
        # Create workflow runs
        for i in range(3):
            run = WorkflowRun(
                run_id=1000000000 + i,
                run_number=10 + i,
                event="push",
                status="completed",
                conclusion="success" if i < 2 else "failure",
                workflow_id=workflow.workflow_id,
                run_started_at=datetime.utcnow() - timedelta(days=3-i, hours=2),
                updated_at=datetime.utcnow() - timedelta(days=3-i, hours=1),
                created_at=datetime.utcnow() - timedelta(days=3-i, hours=2, minutes=30),
                run_duration_ms=(5 + i) * 60 * 1000,  # 5-7 minutes
                queue_duration_ms=30 * 1000,  # 30 seconds
                runner_id=1,
                runner_name="ubuntu-latest",
                runner_group_id=1,
                runner_group_name="GitHub Actions",
                workflow=workflow,
                repository=repo
            )
            db.add(run)
            
            # Create workflow analysis
            analysis = WorkflowAnalysis(
                workflow=workflow,
                workflow_run=run if i > 0 else None,
                status="completed",
                issues_found=2 if i > 0 else 0,
                issues=[
                    {
                        "id": "long-running-job",
                        "title": "Long-running job",
                        "description": "Job runs for more than 5 minutes",
                        "severity": "medium",
                        "category": "performance",
                        "file": ".github/workflows/ci.yml",
                        "line": 10,
                        "details": {
                            "duration_seconds": 350,
                            "recommended_max_seconds": 300
                        },
                        "suggested_fix": "Split the job into smaller, parallel jobs or optimize the build steps."
                    },
                    {
                        "id": "missing-cache",
                        "title": "Missing dependency cache",
                        "description": "Dependencies are not being cached between workflow runs",
                        "severity": "low",
                        "category": "performance",
                        "file": ".github/workflows/ci.yml",
                        "line": 5,
                        "details": {
                            "dependencies": ["node_modules", "venv"]
                        },
                        "suggested_fix": "Add actions/cache to cache dependencies between workflow runs."
                    }
                ] if i > 0 else [],
                total_duration_seconds=(5 + i) * 60,
                queue_duration_seconds=30,
                execution_duration_seconds=(5 + i) * 60 - 30,
                estimated_carbon_footprint_kg=0.05 * (i + 1),
                estimated_cost_usd=0.02 * (i + 1),
                optimization_opportunities=[
                    {
                        "id": "cache-dependencies",
                        "title": "Cache dependencies",
                        "description": "Cache Node.js and Python dependencies to speed up builds",
                        "category": "performance",
                        "estimated_savings": {
                            "time_seconds": 45,
                            "carbon_kg": 0.01,
                            "cost_usd": 0.005
                        },
                        "difficulty": "easy"
                    },
                    {
                        "id": "split-tests",
                        "title": "Split tests into parallel jobs",
                        "description": "Run tests in parallel to reduce total execution time",
                        "category": "performance",
                        "estimated_savings": {
                            "time_seconds": 120,
                            "carbon_kg": 0.02,
                            "cost_usd": 0.01
                        },
                        "difficulty": "medium"
                    }
                ] if i > 0 else [],
                estimated_savings={
                    "time_seconds": 165,
                    "carbon_kg": 0.03,
                    "cost_usd": 0.015
                } if i > 0 else {},
                started_at=datetime.utcnow() - timedelta(days=3-i, hours=2, minutes=5),
                completed_at=datetime.utcnow() - timedelta(days=3-i, hours=1, minutes=55)
            )
            db.add(analysis)
        
        # Create a repository analysis
        repo_analysis = RepositoryAnalysis(
            repository=repo,
            status="completed",
            issues_found=4,
            issues_by_category={
                "github_actions": 2,
                "docker": 1,
                "repository": 1
            },
            issues=[
                {
                    "id": "no-concurrency",
                    "title": "No concurrency controls",
                    "description": "Workflows do not use concurrency controls",
                    "severity": "high",
                    "category": "github_actions",
                    "file": ".github/workflows/ci.yml",
                    "line": 1,
                    "details": {
                        "workflow": "CI"
                    },
                    "suggested_fix": "Add concurrency controls to prevent multiple workflow runs for the same branch/PR."
                },
                {
                    "id": "missing-timeout",
                    "title": "Missing job timeout",
                    "description": "Jobs do not have a timeout set",
                    "severity": "medium",
                    "category": "github_actions",
                    "file": ".github/workflows/ci.yml",
                    "line": 15,
                    "details": {
                        "job": "test"
                    },
                    "suggested_fix": "Add a timeout to prevent jobs from running indefinitely."
                },
                {
                    "id": "large-context",
                    "title": "Large Docker build context",
                    "description": "Docker build includes unnecessary files in the build context",
                    "severity": "medium",
                    "category": "docker",
                    "file": "Dockerfile",
                    "line": 1,
                    "details": {
                        "context_size_mb": 45.2
                    },
                    "suggested_fix": "Add a .dockerignore file to exclude unnecessary files from the build context."
                },
                {
                    "id": "no-dependabot",
                    "title": "Dependabot not configured",
                    "description": "Repository does not use Dependabot for dependency updates",
                    "severity": "low",
                    "category": "repository",
                    "file": ".github/dependabot.yml",
                    "line": None,
                    "details": {},
                    "suggested_fix": "Add a .github/dependabot.yml file to enable automated dependency updates."
                }
            ],
            estimated_savings={
                "time_seconds": 325,
                "carbon_kg": 0.05,
                "cost_usd": 0.02,
                "breakdown": {
                    "github_actions": {
                        "time_seconds": 285,
                        "carbon_kg": 0.04,
                        "cost_usd": 0.015
                    },
                    "docker": {
                        "time_seconds": 40,
                        "carbon_kg": 0.01,
                        "cost_usd": 0.005
                    },
                    "repository": {
                        "time_seconds": 0,
                        "carbon_kg": 0,
                        "cost_usd": 0
                    }
                }
            },
            started_at=datetime.utcnow() - timedelta(hours=2),
            completed_at=datetime.utcnow() - timedelta(hours=1, minutes=45)
        )
        db.add(repo_analysis)
        
        # Create optimizations
        optimization1 = Optimization(
            repository=repo,
            analysis=repo_analysis,
            type="github_actions",
            status="applied",
            title="Add concurrency controls to workflows",
            description="Prevent multiple workflow runs for the same branch/PR",
            details={
                "files_modified": [".github/workflows/ci.yml"],
                "changes": [
                    "Added concurrency configuration to cancel in-progress runs"
                ]
            },
            pr_number=42,
            pr_url="https://github.com/test-org/test-repo/pull/42",
            pr_merged=True,
            pr_merged_at=datetime.utcnow() - timedelta(hours=1),
            estimated_savings={
                "time_seconds": 180,
                "carbon_kg": 0.03,
                "cost_usd": 0.01
            },
            applied_at=datetime.utcnow() - timedelta(hours=1, minutes=30)
        )
        db.add(optimization1)
        
        optimization2 = Optimization(
            repository=repo,
            analysis=repo_analysis,
            type="docker",
            status="pending",
            title="Optimize Docker build context",
            description="Add .dockerignore to exclude unnecessary files",
            details={
                "files_modified": [".dockerignore"],
                "changes": [
                    "Added patterns to exclude development and test files",
                    "Reduced build context size from 45.2MB to 12.8MB"
                ]
            },
            estimated_savings={
                "time_seconds": 40,
                "carbon_kg": 0.01,
                "cost_usd": 0.005
            }
        )
        db.add(optimization2)
        
        # Create a Slack installation
        slack_installation = SlackInstallation(
            team_id="T12345678",
            team_name="Test Team",
            is_enterprise_install=False,
            bot_token="xoxb-123456789012-1234567890123-abcdefghijklmnopqrstuvwx",
            bot_id="B12345678",
            bot_user_id="U12345678",
            bot_scopes="chat:write,commands,im:history,im:write,users:read",
            installed_at=datetime.utcnow() - timedelta(days=7),
            updated_at=datetime.utcnow() - timedelta(days=1)
        )
        db.add(slack_installation)
        
        # Create a Slack message
        slack_message = SlackMessage(
            message_ts="1234567890.123456",
            channel_id="C12345678",
            channel_name="#dev-ops",
            message_type="optimization_notification",
            message_subtype="pr_created",
            text="🚀 New optimization available for test-org/test-repo",
            blocks=[
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": "🚀 *New optimization available for <https://github.com/test-org/test-repo|test-org/test-repo>"
                    }
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": "*Optimization*: Add concurrency controls to workflows\n*Estimated savings*: 3 minutes per workflow run\n*PR*: <https://github.com/test-org/test-repo/pull/42|#42>"
                    }
                },
                {
                    "type": "actions",
                    "elements": [
                        {
                            "type": "button",
                            "text": {
                                "type": "plain_text",
                                "text": "Approve & Merge"
                            },
                            "style": "primary",
                            "value": "approve_merge_pr",
                            "action_id": "approve_merge_pr"
                        },
                        {
                            "type": "button",
                            "text": {
                                "type": "plain_text",
                                "text": "View Details"
                            },
                            "url": "https://github.com/test-org/test-repo/pull/42",
                            "action_id": "view_details"
                        }
                    ]
                }
            ],
            installation=slack_installation,
            entity_type="repository",
            entity_id="test-org/test-repo",
            user_id="U98765432",
            user_name="test.user",
            created_at=datetime.utcnow() - timedelta(hours=2),
            updated_at=datetime.utcnow() - timedelta(hours=2),
            last_updated_ts="1234567890.123456",
            actions_taken=[
                {
                    "type": "viewed",
                    "user_id": "U98765432",
                    "user_name": "test.user",
                    "timestamp": (datetime.utcnow() - timedelta(hours=1, minutes=45)).isoformat()
                }
            ]
        )
        db.add(slack_message)
        
        # Commit all changes
        db.commit()
        print("✅ Database seeded successfully!")
        return True
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error seeding database: {e}", file=sys.stderr)
        return False
    finally:
        db.close()

def main():
    """Main entry point for database seeding."""
    print("🌱 Starting database seeding...")
    
    if create_test_data():
        print("✨ Database seeding completed successfully!")
        return 0
    else:
        print("❌ Database seeding failed", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())

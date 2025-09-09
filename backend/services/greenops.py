import re
import json
from dataclasses import dataclass
from typing import Dict, List, Any, Optional, Tuple
import os
import base64
import requests


@dataclass
class AuditFinding:
    id: str
    title: str
    description: str
    impact: Dict[str, Any]
    severity: str  # low | medium | high
    file_path: Optional[str] = None


def _suggest_dockerignore(repo_files: List[str]) -> Optional[Dict[str, Any]]:
    has_dockerfile = any(path.lower().endswith("dockerfile") or path.lower().endswith("dockerfile.dev") for path in repo_files)
    if not has_dockerfile:
        return None
    has_dockerignore = any(path.lower().endswith(".dockerignore") for path in repo_files)
    if has_dockerignore:
        return None
    dockerignore_content = """
# Dependencies
node_modules
venv
.venv

# Git
.git
.gitignore

# Build artifacts
dist
build
.next
__pycache__
*.pyc
    """.strip()
    return {
        "id": "dockerignore-missing",
        "title": "Add .dockerignore to reduce image context size",
        "description": "Missing .dockerignore leads to large build context and slow builds.",
        "severity": "high",
        "impact": {"estimated_image_context_reduction_pct": 30},
        "proposed_changes": [
            {
                "type": "create",
                "path": ".dockerignore",
                "content": dockerignore_content,
            }
        ],
    }


def _suggest_slim_base_image(dockerfile_content: str) -> Optional[Dict[str, Any]]:
    if not dockerfile_content:
        return None
    lines = dockerfile_content.splitlines()
    from_lines = [l for l in lines if l.strip().lower().startswith("from ")]
    if not from_lines:
        return None
    original = from_lines[0]
    # naive recommendations
    suggestions: List[Tuple[str, str]] = [
        (r"python:(\d+\.\d+)$", r"python:\1-slim"),
        (r"node:(\d+\.\d+)$", r"node:\1-alpine"),
        (r"ubuntu:(\d+\.\d+)$", r"ubuntu:\1"),
    ]
    for pattern, replacement in suggestions:
        if re.search(pattern, original):
            new_from = re.sub(pattern, replacement, original)
            return {
                "id": "dockerfile-slim-base",
                "title": "Use slimmer base image",
                "description": f"Replace '{original.strip()}' with '{new_from.strip()}' to reduce image size.",
                "severity": "medium",
                "impact": {"estimated_image_size_reduction_pct": 20},
                "proposed_changes": [
                    {
                        "type": "modify_line",
                        "path": "Dockerfile",
                        "match": original,
                        "replacement": new_from,
                    }
                ],
            }
    return None


def _suggest_actions_cache(workflow_content: str, path: str) -> Optional[Dict[str, Any]]:
    if not workflow_content:
        return None
    if "actions/cache@" in workflow_content:
        return None
    cache_snippet = """
      - name: Cache dependencies
        uses: actions/cache@v3
        with:
          path: |
            ~/.cache/pip
            node_modules
          key: ${{ runner.os }}-${{ hashFiles('**/package-lock.json', '**/requirements.txt') }}
          restore-keys: |
            ${{ runner.os }}-
    """.rstrip()
    return {
        "id": "ci-add-cache",
        "title": "Add dependency cache to CI",
        "description": "Caching speeds up CI and reduces compute emissions.",
        "severity": "high",
        "impact": {"estimated_ci_time_reduction_pct": 25, "estimated_co2e_reduction_g": 120},
        "proposed_changes": [
            {
                "type": "insert_after",
                "path": path,
                "match": "steps:",
                "content": cache_snippet,
            }
        ],
    }


def _suggest_artifact_retention(workflow_content: str, path: str) -> Optional[Dict[str, Any]]:
    if not workflow_content:
        return None
    if "retention-days:" in workflow_content:
        return None
    return {
        "id": "ci-artifact-retention",
        "title": "Set short artifact retention",
        "description": "Lower artifact retention to reduce storage waste.",
        "severity": "low",
        "impact": {"estimated_storage_reduction_pct": 50},
        "proposed_changes": [
            {
                "type": "append",
                "path": path,
                "content": "\n    retention-days: 3\n",
            }
        ],
    }


def analyze_repo_structure(repo_files: List[str], file_contents: Dict[str, str]) -> Dict[str, Any]:
    findings: List[Dict[str, Any]] = []

    # .dockerignore
    dockerignore_fix = _suggest_dockerignore(repo_files)
    if dockerignore_fix:
        findings.append(dockerignore_fix)

    # Dockerfile base image slimming
    dockerfile_paths = [p for p in repo_files if p.lower().endswith("dockerfile")]
    for path in dockerfile_paths:
        dockerfile_content = file_contents.get(path, "")
        slim_fix = _suggest_slim_base_image(dockerfile_content)
        if slim_fix:
            slim_fix["file_path"] = path
            findings.append(slim_fix)

    # GitHub Actions workflows
    workflow_paths = [p for p in repo_files if p.startswith(".github/workflows/") and p.endswith((".yml", ".yaml"))]
    for path in workflow_paths:
        content = file_contents.get(path, "")
        cache_fix = _suggest_actions_cache(content, path)
        if cache_fix:
            findings.append(cache_fix)
        retention_fix = _suggest_artifact_retention(content, path)
        if retention_fix:
            findings.append(retention_fix)

    return {
        "summary": {
            "total_findings": len(findings),
            "high": sum(1 for f in findings if f.get("severity") == "high"),
            "medium": sum(1 for f in findings if f.get("severity") == "medium"),
            "low": sum(1 for f in findings if f.get("severity") == "low"),
        },
        "findings": findings,
    }


def estimate_impact_totals(findings: List[Dict[str, Any]]) -> Dict[str, Any]:
    total_ci_reduction = 0
    total_image_reduction = 0
    total_storage_reduction = 0
    total_co2e_reduction_g = 0
    for f in findings:
        impact = f.get("impact", {})
        total_ci_reduction += int(impact.get("estimated_ci_time_reduction_pct", 0))
        total_image_reduction += int(impact.get("estimated_image_size_reduction_pct", 0))
        total_storage_reduction += int(impact.get("estimated_storage_reduction_pct", 0))
        total_co2e_reduction_g += int(impact.get("estimated_co2e_reduction_g", 0))
    return {
        "ci_time_reduction_pct": total_ci_reduction,
        "image_size_reduction_pct": total_image_reduction,
        "storage_reduction_pct": total_storage_reduction,
        "co2e_reduction_g": total_co2e_reduction_g,
    }


def format_slack_summary(repo: str, findings: List[Dict[str, Any]]) -> Dict[str, Any]:
    totals = estimate_impact_totals(findings)
    blocks = [
        {"type": "section", "text": {"type": "mrkdwn", "text": f"*GreenOps Copilot* scanned `{repo}` and found *{len(findings)}* optimizations."}},
        {"type": "section", "fields": [
            {"type": "mrkdwn", "text": f"CI: -{totals['ci_time_reduction_pct']}%"},
            {"type": "mrkdwn", "text": f"Image: -{totals['image_size_reduction_pct']}%"},
            {"type": "mrkdwn", "text": f"Storage: -{totals['storage_reduction_pct']}%"},
            {"type": "mrkdwn", "text": f"CO2e: -{totals['co2e_reduction_g']} g/run"},
        ]},
    ]
    for f in findings[:3]:
        blocks.append({
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"• *{f['title']}* — {f['description']}"}
        })
    blocks.append({
        "type": "actions",
        "elements": [
            {"type": "button", "text": {"type": "plain_text", "text": "Approve and merge"}, "style": "primary", "action_id": "approve_merge"},
            {"type": "button", "text": {"type": "plain_text", "text": "Ask for revision"}, "action_id": "ask_revision"},
        ]
    })
    return {"blocks": blocks}


def stub_create_github_pr(repo: str, branch: str, title: str, body: str, changes: List[Dict[str, Any]]) -> Dict[str, Any]:
    # In the MVP we simulate a PR for the demo
    return {
        "url": f"https://github.com/{repo}/pull/123",
        "branch": branch,
        "title": title,
        "body": body,
        "changes": changes,
        "number": 123,
        "state": "open",
    }


def fetch_github_repo_tree(owner_repo: str, branch: str = "main") -> Dict[str, Any]:
    """Fetch file list and contents for a repo (shallow) using GitHub API. Requires GITHUB_TOKEN for private repos."""
    token = os.getenv("GITHUB_TOKEN", "")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    api = f"https://api.github.com/repos/{owner_repo}/git/trees/{branch}?recursive=1"
    r = requests.get(api, headers=headers, timeout=20)
    r.raise_for_status()
    tree = r.json().get("tree", [])
    repo_files: List[str] = [t["path"] for t in tree if t.get("type") == "blob"]
    # Pull select files we care about
    interesting = [p for p in repo_files if p.endswith(("Dockerfile", ".yml", ".yaml")) or p.startswith(".github/workflows/")]
    file_contents: Dict[str, str] = {}
    for path in interesting[:50]:
        fr = requests.get(f"https://api.github.com/repos/{owner_repo}/contents/{path}?ref={branch}", headers=headers, timeout=20)
        if fr.status_code == 200:
            data = fr.json()
            if isinstance(data, dict) and data.get("encoding") == "base64":
                try:
                    file_contents[path] = base64.b64decode(data.get("content", "").encode()).decode(errors="ignore")
                except Exception:
                    file_contents[path] = ""
            elif isinstance(data, dict) and data.get("content"):
                file_contents[path] = data.get("content", "")
    return {"repo_files": repo_files, "file_contents": file_contents}



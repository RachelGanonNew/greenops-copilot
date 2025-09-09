"""
GitHub integration models for GreenOps Copilot
"""
from datetime import datetime
from typing import Dict, List, Optional, Any
from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship

from .base import Base

class GitHubInstallation(Base):
    """GitHub App installation model"""
    __tablename__ = "github_installations"
    
    id = Column(Integer, primary_key=True, index=True)
    installation_id = Column(Integer, unique=True, index=True, nullable=False)  # GitHub's installation ID
    account_id = Column(Integer, nullable=False)  # GitHub's account ID (user or organization)
    account_login = Column(String(255), nullable=False)  # GitHub username or org name
    account_type = Column(String(50), nullable=False)  # User or Organization
    target_type = Column(String(50), nullable=False)  # User or Organization
    
    # Installation permissions and events
    permissions = Column(JSON, default=dict, nullable=False)
    events = Column(JSON, default=list, nullable=False)  # Webhook events
    
    # Authentication
    access_token = Column(Text, nullable=True)
    access_token_expires_at = Column(DateTime, nullable=True)
    
    # Relationships
    repositories = relationship("Repository", back_populates="github_installation", cascade="all, delete-orphan")
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<GitHubInstallation {self.installation_id} for {self.account_login} ({self.account_type})>"
    
    @property
    def is_organization(self) -> bool:
        """Check if this is an organization installation"""
        return self.account_type.lower() == "organization"
    
    @property
    def is_user(self) -> bool:
        """Check if this is a user installation"""
        return self.account_type.lower() == "user"
    
    @property
    def has_access_token_expired(self) -> bool:
        """Check if the access token has expired"""
        if not self.access_token or not self.access_token_expires_at:
            return True
        return datetime.utcnow() >= self.access_token_expires_at


class GitHubRepository(Base):
    """GitHub repository model (denormalized from Repository for easier querying)"""
    __tablename__ = "github_repositories"
    
    id = Column(Integer, primary_key=True, index=True)
    repo_id = Column(Integer, unique=True, index=True, nullable=False)  # GitHub's repository ID
    name = Column(String(255), nullable=False)
    full_name = Column(String(255), unique=True, index=True, nullable=False)
    private = Column(Boolean, default=False, nullable=False)
    html_url = Column(String(512), nullable=False)
    description = Column(Text, nullable=True)
    
    # Repository settings
    default_branch = Column(String(255), default="main", nullable=False)
    language = Column(String(100), nullable=True)
    archived = Column(Boolean, default=False, nullable=False)
    disabled = Column(Boolean, default=False, nullable=False)
    
    # GitHub App installation
    installation_id = Column(Integer, ForeignKey("github_installations.id", ondelete="CASCADE"), nullable=True)
    installation = relationship("GitHubInstallation", backref="github_repos")
    
    # Timestamps
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    pushed_at = Column(DateTime, nullable=True)
    
    # Denormalized from Repository for easier querying
    last_analyzed_at = Column(DateTime, nullable=True)
    last_optimized_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<GitHubRepository {self.full_name}>"
    
    @property
    def owner(self) -> str:
        """Get the repository owner"""
        return self.full_name.split("/")[0] if "/" in self.full_name else ""
    
    @property
    def repo_name(self) -> str:
        """Get the repository name"""
        return self.full_name.split("/")[1] if "/" in self.full_name else self.full_name
    
    @property
    def needs_analysis(self) -> bool:
        """Check if the repository needs analysis"""
        if not self.last_analyzed_at:
            return True
        
        # If the repository was updated after the last analysis, it needs re-analysis
        return self.updated_at and self.updated_at > self.last_analyzed_at

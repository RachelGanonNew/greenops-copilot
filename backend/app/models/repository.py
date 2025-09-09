"""
Repository models for GreenOps Copilot
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship

from .base import Base

class Repository(Base):
    """GitHub repository model"""
    __tablename__ = "repositories"
    
    id = Column(Integer, primary_key=True, index=True)
    github_id = Column(Integer, unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    full_name = Column(String(255), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    html_url = Column(String(512), nullable=False)
    clone_url = Column(String(512), nullable=True)
    default_branch = Column(String(255), default="main", nullable=False)
    private = Column(Boolean, default=False, nullable=False)
    language = Column(String(100), nullable=True)
    size = Column(Integer, default=0)  # Size in KB
    stargazers_count = Column(Integer, default=0)
    forks_count = Column(Integer, default=0)
    open_issues_count = Column(Integer, default=0)
    archived = Column(Boolean, default=False, nullable=False)
    disabled = Column(Boolean, default=False, nullable=False)
    
    # Relationships
    github_installation_id = Column(Integer, ForeignKey("github_installations.id"), nullable=True)
    github_installation = relationship("GitHubInstallation", back_populates="repositories")
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    pushed_at = Column(DateTime, nullable=True)
    
    # Analysis and optimization tracking
    last_analyzed_at = Column(DateTime, nullable=True)
    last_optimized_at = Column(DateTime, nullable=True)
    is_analyzing = Column(Boolean, default=False, nullable=False)
    is_optimizing = Column(Boolean, default=False, nullable=False)
    
    # Relationships
    analyses = relationship("RepositoryAnalysis", back_populates="repository", cascade="all, delete-orphan")
    optimizations = relationship("Optimization", back_populates="repository", cascade="all, delete-orphan")
    workflows = relationship("Workflow", back_populates="repository", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Repository {self.full_name}>"
    
    @property
    def owner(self) -> str:
        """Get the repository owner"""
        return self.full_name.split("/")[0] if "/" in self.full_name else ""
    
    @property
    def repo_name(self) -> str:
        """Get the repository name"""
        return self.full_name.split("/")[1] if "/" in self.full_name else self.full_name


class RepositoryAnalysis(Base):
    """Repository analysis results"""
    __tablename__ = "repository_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id", ondelete="CASCADE"), nullable=False)
    
    # Analysis metadata
    status = Column(String(50), default="pending", nullable=False)  # pending, running, completed, failed
    error_message = Column(Text, nullable=True)
    
    # Analysis results
    issues_found = Column(Integer, default=0, nullable=False)
    issues_by_category = Column(JSON, default=dict, nullable=False)
    issues = Column(JSON, default=list, nullable=False)
    
    # Savings estimates
    estimated_savings = Column(JSON, default=dict, nullable=False)  # {ci: {...}, docker: {...}, total: {...}}
    
    # Timestamps
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    repository = relationship("Repository", back_populates="analyses")
    
    def __repr__(self):
        return f"<RepositoryAnalysis {self.id} for {self.repository_id}>"


class Optimization(Base):
    """Optimization applied to a repository"""
    __tablename__ = "optimizations"
    
    id = Column(Integer, primary_key=True, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id", ondelete="CASCADE"), nullable=False)
    analysis_id = Column(Integer, ForeignKey("repository_analyses.id", ondelete="SET NULL"), nullable=True)
    
    # Optimization metadata
    type = Column(String(100), nullable=False)  # workflow, docker, repository
    status = Column(String(50), default="pending", nullable=False)  # pending, applied, failed, reverted
    error_message = Column(Text, nullable=True)
    
    # Optimization details
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    details = Column(JSON, default=dict, nullable=False)  # Additional metadata
    
    # PR information (if applicable)
    pr_number = Column(Integer, nullable=True)
    pr_url = Column(String(512), nullable=True)
    pr_merged = Column(Boolean, default=False, nullable=False)
    pr_merged_at = Column(DateTime, nullable=True)
    
    # Savings estimates
    estimated_savings = Column(JSON, default=dict, nullable=False)
    
    # Timestamps
    applied_at = Column(DateTime, nullable=True)
    reverted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    repository = relationship("Repository", back_populates="optimizations")
    analysis = relationship("RepositoryAnalysis", backref="optimizations")
    
    def __repr__(self):
        return f"<Optimization {self.id} for {self.repository_id} ({self.type})>"
    
    @property
    def is_applied(self) -> bool:
        """Check if the optimization has been applied"""
        return self.status == "applied"
    
    @property
    def is_reverted(self) -> bool:
        """Check if the optimization has been reverted"""
        return self.status == "reverted"
    
    @property
    def is_pending(self) -> bool:
        """Check if the optimization is pending"""
        return self.status == "pending"
    
    @property
    def has_pr(self) -> bool:
        """Check if the optimization has an associated PR"""
        return bool(self.pr_number and self.pr_url)

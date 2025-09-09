"""
Workflow models for GreenOps Copilot
"""
from datetime import datetime
from typing import Dict, List, Optional, Any
from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, JSON, Text, Float
from sqlalchemy.orm import relationship

from .base import Base

class Workflow(Base):
    """GitHub Actions workflow model"""
    __tablename__ = "workflows"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(String(100), nullable=False)  # GitHub's workflow ID
    node_id = Column(String(100), nullable=True)  # GitHub's node ID
    name = Column(String(255), nullable=False)
    path = Column(String(512), nullable=False)  # Path to the workflow file
    state = Column(String(50), nullable=False)  # active, deleted, disabled_fork, disabled_inactivity, etc.
    
    # Repository relationship
    repository_id = Column(Integer, ForeignKey("repositories.id", ondelete="CASCADE"), nullable=False)
    repository = relationship("Repository", back_populates="workflows")
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Analysis and optimization tracking
    last_analyzed_at = Column(DateTime, nullable=True)
    last_optimized_at = Column(DateTime, nullable=True)
    
    # Relationships
    runs = relationship("WorkflowRun", back_populates="workflow", cascade="all, delete-orphan")
    analyses = relationship("WorkflowAnalysis", back_populates="workflow", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Workflow {self.name} ({self.path})>"
    
    @property
    def filename(self) -> str:
        """Get the workflow filename"""
        return self.path.split("/")[-1] if "/" in self.path else self.path


class WorkflowRun(Base):
    """GitHub Actions workflow run model"""
    __tablename__ = "workflow_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(BigInteger, unique=True, nullable=False)  # GitHub's run ID
    run_number = Column(Integer, nullable=False)
    event = Column(String(100), nullable=False)  # push, pull_request, schedule, etc.
    status = Column(String(50), nullable=False)  # queued, in_progress, completed
    conclusion = Column(String(50), nullable=True)  # success, failure, cancelled, etc.
    workflow_id = Column(String(100), nullable=False)  # GitHub's workflow ID
    
    # Timing information
    run_started_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, nullable=False)
    
    # Resource usage
    run_duration_ms = Column(Integer, nullable=True)  # Duration in milliseconds
    queue_duration_ms = Column(Integer, nullable=True)  # Time spent in queue in milliseconds
    
    # Runner information
    runner_id = Column(Integer, nullable=True)
    runner_name = Column(String(255), nullable=True)
    runner_group_id = Column(Integer, nullable=True)
    runner_group_name = Column(String(255), nullable=True)
    
    # Workflow relationship
    workflow_id = Column(Integer, ForeignKey("workflows.id", ondelete="CASCADE"), nullable=False)
    workflow = relationship("Workflow", back_populates="runs")
    
    # Repository relationship (denormalized for easier querying)
    repository_id = Column(Integer, ForeignKey("repositories.id", ondelete="CASCADE"), nullable=False)
    repository = relationship("Repository")
    
    # Analysis relationship
    analysis = relationship("WorkflowAnalysis", back_populates="workflow_run", uselist=False)
    
    def __repr__(self):
        return f"<WorkflowRun {self.run_id} ({self.status})>"
    
    @property
    def duration_seconds(self) -> float:
        """Get the run duration in seconds"""
        if self.run_duration_ms:
            return self.run_duration_ms / 1000.0
        return 0.0
    
    @property
    def queue_duration_seconds(self) -> float:
        """Get the queue duration in seconds"""
        if self.queue_duration_ms:
            return self.queue_duration_ms / 1000.0
        return 0.0


class WorkflowAnalysis(Base):
    """Analysis of a workflow run"""
    __tablename__ = "workflow_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Relationships
    workflow_id = Column(Integer, ForeignKey("workflows.id", ondelete="CASCADE"), nullable=False)
    workflow = relationship("Workflow", back_populates="analyses")
    
    workflow_run_id = Column(Integer, ForeignKey("workflow_runs.id", ondelete="CASCADE"), nullable=True)
    workflow_run = relationship("WorkflowRun", back_populates="analysis")
    
    # Analysis metadata
    status = Column(String(50), default="pending", nullable=False)  # pending, running, completed, failed
    error_message = Column(Text, nullable=True)
    
    # Analysis results
    issues_found = Column(Integer, default=0, nullable=False)
    issues = Column(JSON, default=list, nullable=False)  # List of issues found
    
    # Performance metrics
    total_duration_seconds = Column(Float, nullable=True)
    queue_duration_seconds = Column(Float, nullable=True)
    execution_duration_seconds = Column(Float, nullable=True)
    
    # Resource usage
    estimated_carbon_footprint_kg = Column(Float, nullable=True)
    estimated_cost_usd = Column(Float, nullable=True)
    
    # Optimization opportunities
    optimization_opportunities = Column(JSON, default=list, nullable=False)
    estimated_savings = Column(JSON, default=dict, nullable=False)  # {time: seconds, carbon: kg, cost: USD}
    
    # Timestamps
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<WorkflowAnalysis {self.id} for WorkflowRun {self.workflow_run_id}>"
    
    @property
    def is_completed(self) -> bool:
        """Check if the analysis is completed"""
        return self.status == "completed"
    
    @property
    def has_issues(self) -> bool:
        """Check if the analysis found any issues"""
        return self.issues_found > 0
    
    @property
    def has_optimization_opportunities(self) -> bool:
        """Check if there are optimization opportunities"""
        return bool(self.optimization_opportunities)
    
    def get_optimization_estimate(self, metric: str) -> float:
        """Get the estimated savings for a specific metric"""
        return self.estimated_savings.get(metric, 0.0)

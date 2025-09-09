"""
Slack integration models for GreenOps Copilot
"""
from datetime import datetime
from typing import Dict, List, Optional, Any
from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship

from .base import Base

class SlackInstallation(Base):
    """Slack app installation model"""
    __tablename__ = "slack_installations"
    
    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(String(50), unique=True, index=True, nullable=False)
    team_name = Column(String(255), nullable=True)
    enterprise_id = Column(String(50), nullable=True)
    enterprise_name = Column(String(255), nullable=True)
    is_enterprise_install = Column(Boolean, default=False, nullable=False)
    
    # Bot token and scopes
    bot_token = Column(Text, nullable=True)
    bot_id = Column(String(50), nullable=True)
    bot_user_id = Column(String(50), nullable=True)
    bot_scopes = Column(Text, nullable=True)  # Comma-separated list of scopes
    
    # User token and scopes (for user tokens)
    user_id = Column(String(50), nullable=True)
    user_token = Column(Text, nullable=True)
    user_scopes = Column(Text, nullable=True)  # Comma-separated list of scopes
    
    # Installation metadata
    token_type = Column(String(50), nullable=True)  # bot, user, app
    app_id = Column(String(50), nullable=True)
    
    # Relationships
    messages = relationship("SlackMessage", back_populates="installation", cascade="all, delete-orphan")
    
    # Timestamps
    installed_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Token rotation (if enabled)
    token_rotated_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<SlackInstallation {self.team_name} ({self.team_id})>"
    
    @property
    def is_bot_installed(self) -> bool:
        """Check if the bot is installed"""
        return bool(self.bot_token)
    
    @property
    def is_user_installed(self) -> bool:
        """Check if a user token is installed"""
        return bool(self.user_token)
    
    @property
    def has_valid_token(self) -> bool:
        """Check if the installation has a valid token"""
        return bool(self.bot_token or self.user_token)
    
    def get_scopes(self) -> List[str]:
        """Get the list of scopes for this installation"""
        scopes = []
        if self.bot_scopes:
            scopes.extend(scope.strip() for scope in self.bot_scopes.split(","))
        if self.user_scopes:
            scopes.extend(scope.strip() for scope in self.user_scopes.split(","))
        return list(set(scopes))  # Remove duplicates
    
    def has_scope(self, scope: str) -> bool:
        """Check if the installation has a specific scope"""
        scopes = self.get_scopes()
        return any(s.startswith(scope) for s in scopes)


class SlackMessage(Base):
    """Slack message model for tracking sent messages"""
    __tablename__ = "slack_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    message_ts = Column(String(50), nullable=False)  # Slack's timestamp ID for the message
    channel_id = Column(String(50), nullable=False, index=True)
    channel_name = Column(String(255), nullable=True)
    thread_ts = Column(String(50), nullable=True)  # For threaded messages
    
    # Message metadata
    message_type = Column(String(50), nullable=False)  # optimization_notification, analysis_report, etc.
    message_subtype = Column(String(50), nullable=True)  # More specific type if needed
    
    # Message content (denormalized for easier querying)
    text = Column(Text, nullable=True)
    blocks = Column(JSON, nullable=True)  # Slack block kit blocks
    
    # Reference to the installation
    installation_id = Column(Integer, ForeignKey("slack_installations.id", ondelete="CASCADE"), nullable=False)
    installation = relationship("SlackInstallation", back_populates="messages")
    
    # Reference to the related entity (e.g., repository, workflow, PR)
    entity_type = Column(String(50), nullable=True)  # repository, workflow, pr, etc.
    entity_id = Column(String(100), nullable=True)  # ID of the related entity
    
    # User who triggered the message (if applicable)
    user_id = Column(String(50), nullable=True)
    user_name = Column(String(255), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # For tracking message updates
    last_updated_ts = Column(String(50), nullable=True)
    
    # For tracking user interactions
    actions_taken = Column(JSON, default=list, nullable=True)  # List of actions taken on this message
    
    def __repr__(self):
        return f"<SlackMessage {self.message_ts} in {self.channel_name or self.channel_id}>"
    
    @property
    def permalink(self) -> str:
        """Get the permalink to this message"""
        return f"https://{self.installation.enterprise_id or self.installation.team_id}.slack.com/archives/{self.channel_id}/p{self.message_ts.replace('.', '')}"
    
    def add_action(self, action_type: str, user_id: str, user_name: str, **kwargs) -> None:
        """Add an action to the message"""
        if not self.actions_taken:
            self.actions_taken = []
            
        action = {
            "type": action_type,
            "user_id": user_id,
            "user_name": user_name,
            "timestamp": datetime.utcnow().isoformat(),
            **kwargs
        }
        self.actions_taken.append(action)
    
    def get_action_count(self, action_type: str) -> int:
        """Get the count of a specific action type"""
        if not self.actions_taken:
            return 0
        return sum(1 for a in self.actions_taken if a.get("type") == action_type)

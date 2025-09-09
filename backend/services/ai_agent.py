import os
import json
from typing import Dict, List, Optional, Any, AsyncGenerator
from pydantic import BaseModel, Field
from enum import Enum
import logging
import requests
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AgentActionType(str, Enum):
    SUGGEST_ALTERNATIVE = "suggest_alternative"
    SET_GOAL = "set_goal"
    PROVIDE_TIP = "provide_tip"
    SCHEDULE_ACTIVITY = "schedule_activity"
    SEND_REMINDER = "send_reminder"

class AgentAction(BaseModel):
    """Represents an action that the AI agent can take"""
    action_type: AgentActionType
    title: str
    description: str
    priority: str = "medium"  # low, medium, high
    metadata: Dict[str, Any] = Field(default_factory=dict)

class EcoCommitAgent:
    """
    AI agent that provides personalized sustainability recommendations and actions
    based on user's carbon footprint and spending patterns.
    """
    
    def __init__(self, user_id: str, db_session):
        self.user_id = user_id
        self.db_session = db_session
        self.base_url = os.getenv("BACKEND_URL", "http://localhost:8000")
        
    async def analyze_spending_patterns(self) -> List[Dict]:
        """Analyze user's spending patterns to identify sustainability opportunities"""
        try:
            # Get user's recent transactions
            response = requests.get(
                f"{self.base_url}/api/users/{self.user_id}/transactions",
                params={"limit": 100}  # Get last 100 transactions
            )
            response.raise_for_status()
            transactions = response.json().get("items", [])
            
            # Simple analysis (can be enhanced with ML models)
            category_spending = {}
            for tx in transactions:
                category = tx.get("category")
                amount = tx.get("amount", 0)
                if category in category_spending:
                    category_spending[category] += amount
                else:
                    category_spending[category] = amount
            
            return [
                {"category": cat, "total_spent": total}
                for cat, total in sorted(category_spending.items(), key=lambda x: x[1], reverse=True)
            ]
            
        except Exception as e:
            logger.error(f"Error analyzing spending patterns: {str(e)}")
            return []
    
    async def generate_actions(self) -> List[AgentAction]:
        """Generate personalized actions for the user"""
        actions = []
        
        # Get spending patterns
        spending_patterns = await self.analyze_spending_patterns()
        
        # Generate actions based on spending patterns
        for pattern in spending_patterns[:3]:  # Top 3 spending categories
            category = pattern["category"]
            amount = pattern["total_spent"]
            
            if category.lower() in ["food", "dining", "groceries"]:
                actions.append(AgentAction(
                    action_type=AgentActionType.SUGGEST_ALTERNATIVE,
                    title=f"Eco-friendly {category} options",
                    description=f"Consider trying these sustainable food options to reduce your carbon footprint.",
                    priority="high",
                    metadata={"category": category, "savings_kg": 15.2}
                ))
            elif category.lower() in ["transportation", "travel"]:
                actions.append(AgentAction(
                    action_type=AgentActionType.SUGGEST_ALTERNATIVE,
                    title="Eco-friendly transportation",
                    description="Consider using public transport or carpooling to reduce emissions.",
                    priority="medium",
                    metadata={"savings_kg": 8.7}
                ))
        
        # Add general sustainability tips
        actions.extend([
            AgentAction(
                action_type=AgentActionType.PROVIDE_TIP,
                title="Energy-saving tip",
                description="Lower your thermostat by 1°C to save up to 10% on your heating bill and reduce carbon emissions.",
                priority="low",
                metadata={"savings_kg": 0.3, "timeframe": "monthly"}
            ),
            AgentAction(
                action_type=AgentActionType.PROVIDE_TIP,
                title="Sustainable shopping",
                description="Choose products with minimal packaging to reduce waste and carbon footprint.",
                priority="medium",
                metadata={"savings_kg": 5.0, "timeframe": "monthly"}
            )
        ])
        
        # Sort by priority and limit the number of actions
        priority_order = {"high": 0, "medium": 1, "low": 2}
        actions.sort(key=lambda x: (priority_order.get(x.priority, 2), x.created_at))
        
        return actions[:limit]
        
    async def chat(self, message: str) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Process a chat message and stream the response
        
        Args:
            message: User's message
            
        Yields:
            Dictionary with chat response chunks
        """
        try:
            # Add user message to chat history
            self.chat_history.append(ChatMessage(
                role="user",
                content=message,
                metadata={"timestamp": datetime.utcnow().isoformat()}
            ))
            
            # Get relevant context for the chat
            context = await self._get_chat_context(message)
            
            # Prepare messages for the language model
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": f"Context: {context}\n\nUser: {message}"}
            ]
            
            # Stream the response from the language model
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=messages,
                temperature=0.7,
                stream=True
            )
            
            full_response = ""
            for chunk in response:
                delta = chunk.choices[0].delta
                if "content" in delta:
                    content = delta["content"]
                    full_response += content
                    yield {"content": content, "is_final": False}
            
            # Add assistant's response to chat history
            self.chat_history.append(ChatMessage(
                role="assistant",
                content=full_response,
                metadata={"timestamp": datetime.utcnow().isoformat()}
            ))
            
            yield {"content": "", "is_final": True, "message_id": str(uuid.uuid4())}
            
        except Exception as e:
            logger.error(f"Error in chat: {str(e)}", exc_info=True)
            error_msg = "I'm sorry, I encountered an error. Please try again later."
            yield {"content": error_msg, "is_final": True, "error": str(e)}
    
    async def _get_chat_context(self, message: str) -> str:
        """
        Get relevant context for the chat based on the user's message
        """
        context = []
        
        # Check if the message is about spending or carbon footprint
        spending_terms = ["spend", "purchase", "buy", "transaction", "money", "cost"]
        footprint_terms = ["carbon", "footprint", "emission", "sustainable", "eco"]
        
        if any(term in message.lower() for term in spending_terms + footprint_terms):
            analysis = await self.analyze_spending_patterns()
            if "error" not in analysis:
                context.append("User's spending analysis:")
                for category, amount in analysis.get("top_spending_categories", []):
                    context.append(f"- Spent ${amount:.2f} on {category}")
                
                for category, intensity in analysis.get("high_impact_categories", [])[:3]:
                    context.append(f"- {category}: {intensity:.2f} kg CO2 per $")
        
        # Add recent chat history as context
        if len(self.chat_history) > 1:
            context.append("Recent conversation:")
            for msg in self.chat_history[-3:]:  # Last 3 messages
                context.append(f"{msg.role}: {msg.content[:100]}" + ("..." if len(msg.content) > 100 else ""))
        
        return "\n".join(context) if context else "No relevant context found."
    
    def _get_suggested_alternatives(self, category: str) -> List[Dict]:
        """Get suggested alternatives for a spending category"""
        alternatives = {
            "transportation": [
                {"name": "Public transit", "savings_kg": 0.2, "description": "per mile"},
                {"name": "Biking", "savings_kg": 0.3, "description": "per mile"},
                {"name": "Carpooling", "savings_kg": 0.15, "description": "per mile"}
            ],
            "food": [
                {"name": "Plant-based meals", "savings_kg": 5.0, "description": "per meal"},
                {"name": "Local produce", "savings_kg": 0.5, "description": "per meal"},
                {"name": "Seasonal foods", "savings_kg": 0.3, "description": "per meal"}
            ],
            "shopping": [
                {"name": "Second-hand items", "savings_kg": 10.0, "description": "per item"},
                {"name": "Eco-friendly products", "savings_kg": 2.0, "description": "per item"},
                {"name": "Minimal packaging", "savings_kg": 1.5, "description": "per item"}
            ]
        }
        
        return alternatives.get(category.lower(), [
            {"name": "Look for sustainable alternatives", "savings_kg": 2.0, "description": "per purchase"}
        ])
    
    async def get_weekly_summary(self) -> Dict[str, Any]:
        """
        Generate a weekly sustainability summary for the user
        """
        try:
            # Get user's carbon footprint data
            response = requests.get(
                f"{self.base_url}/api/users/{self.user_id}/footprint"
            )
            response.raise_for_status()
            footprint_data = response.json()
            
            # Get historical data for comparison
            history_response = requests.get(
                f"{self.base_url}/api/users/{self.user_id}/footprint/history",
                params={"days": 7}
            )
            history_data = history_response.json() if history_response.status_code == 200 else []
            
            # Calculate changes
            current_footprint = footprint_data.get("total_kg", 0)
            previous_footprint = history_data[-2]["total_kg"] if len(history_data) > 1 else current_footprint
            change_percent = ((current_footprint - previous_footprint) / previous_footprint * 100) \
                if previous_footprint > 0 else 0
            
            # Get top spending categories and their carbon impact
            spending_patterns = await self.analyze_spending_patterns()
            top_categories = [
                {"name": item["category"], "amount": item["total_spent"], "carbon_kg": item["total_spent"] * 0.2}
                for item in spending_patterns[:3]  # Top 3 categories
            ]
            
            # Get recommended actions
            actions = await self.generate_actions()
            
            return {
                "current_footprint_kg": current_footprint,
                "change_percent": change_percent,
                "change_direction": "up" if change_percent > 0 else "down" if change_percent < 0 else "neutral",
                "top_categories": top_categories,
                "recommended_actions": [
                    {
                        "title": action.title,
                        "description": action.description,
                        "priority": action.priority,
                        "savings_kg": action.metadata.get("savings_kg", 0)
                    }
                    for action in actions[:3]  # Top 3 actions
                ],
                "high_impact_areas": [
                    {"category": cat["name"], "intensity": 0.7}  # Example intensity
                    for cat in top_categories
                ]
            }
            
        except Exception as e:
            logger.error(f"Error generating weekly summary: {str(e)}", exc_info=True)
            return {
                "error": str(e),
                "current_footprint_kg": 0,
                "change_percent": 0,
                "change_direction": "neutral",
                "top_categories": [],
                "recommended_actions": [],
                "high_impact_areas": []
            }

from typing import Dict, List, Optional
from enum import Enum
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TransactionType(str, Enum):
    GROCERIES = "groceries"
    DINING = "dining"
    COFFEE = "coffee"
    CLOTHING = "clothing"
    ELECTRONICS = "electronics"
    HOME = "home"
    BEAUTY = "beauty"
    PUBLIC_TRANSPORT = "public_transport"
    RIDE_SHARE = "ride_share"
    CAR_RENTAL = "car_rental"
    FLIGHTS = "flights"
    UTILITIES = "utilities"
    RENEWABLES = "renewables"
    ENTERTAINMENT = "entertainment"

# Emission factors (kg CO2e per unit)
EMISSION_FACTORS = {
    # Food & Beverages (per $1 spent)
    TransactionType.GROCERIES: 0.5,  # Average grocery emissions
    TransactionType.DINING: 0.8,     # Restaurant meals have higher emissions
    TransactionType.COFFEE: 0.2,     # Per coffee
    
    # Shopping (per $1 spent)
    TransactionType.CLOTHING: 0.3,
    TransactionType.ELECTRONICS: 0.4,
    TransactionType.HOME: 0.25,
    TransactionType.BEAUTY: 0.35,
    
    # Transportation
    TransactionType.PUBLIC_TRANSPORT: 0.1,  # Per $1 spent
    TransactionType.RIDE_SHARE: 0.3,        # Per $1 spent
    TransactionType.CAR_RENTAL: 0.5,        # Per $1 spent
    TransactionType.FLIGHTS: 0.25,          # Per $1 spent (average)
    
    # Home
    TransactionType.UTILITIES: 0.6,    # Per $1 spent
    TransactionType.RENEWABLES: 0.1,   # Per $1 spent
    
    # Other
    TransactionType.ENTERTAINMENT: 0.2,  # Per $1 spent
}

class CarbonCalculator:
    """
    Service for calculating carbon footprint from transactions.
    """
    
    @staticmethod
    def calculate_transaction_footprint(amount: float, category: str) -> float:
        """
        Calculate carbon footprint for a single transaction.
        
        Args:
            amount: Transaction amount in USD
            category: Transaction category
            
        Returns:
            Carbon footprint in kg CO2e
        """
        try:
            transaction_type = TransactionType(category)
            emission_factor = EMISSION_FACTORS.get(transaction_type, 0.3)  # Default factor
            return amount * emission_factor
        except ValueError:
            logger.warning(f"Unknown transaction category: {category}")
            return amount * 0.3  # Default factor for unknown categories
    
    @staticmethod
    def calculate_total_footprint(transactions: List[Dict]) -> Dict[str, float]:
        """
        Calculate total carbon footprint from a list of transactions.
        
        Args:
            transactions: List of transaction dictionaries with 'amount' and 'category' keys
            
        Returns:
            Dictionary with total footprint and breakdown by category
        """
        total = 0.0
        by_category = {}
        
        for tx in transactions:
            amount = float(tx.get('amount', 0))
            category = tx.get('category', '')
            
            if amount <= 0:
                continue
                
            footprint = CarbonCalculator.calculate_transaction_footprint(amount, category)
            total += footprint
            
            # Add to category total
            if category in by_category:
                by_category[category] += footprint
            else:
                by_category[category] = footprint
        
        return {
            'total_kg': round(total, 2),
            'by_category': {k: round(v, 2) for k, v in by_category.items()}
        }
    
    @staticmethod
    def get_savings_opportunities(transactions: List[Dict]) -> List[Dict]:
        """
        Generate personalized savings opportunities based on transaction history.
        
        Args:
            transactions: List of transaction dictionaries
            
        Returns:
            List of savings opportunities
        """
        opportunities = []
        
        # Analyze spending patterns
        category_spend = {}
        for tx in transactions:
            category = tx.get('category')
            amount = float(tx.get('amount', 0))
            if category:
                category_spend[category] = category_spend.get(category, 0) + amount
        
        # Generate opportunities based on spending patterns
        if category_spend.get(TransactionType.RIDE_SHARE, 0) > 100:  # If spending > $100 on ride shares
            opportunities.append({
                'category': 'transportation',
                'title': 'Use Public Transport',
                'description': f'Switch to public transport for some of your rides to save up to 75% on emissions',
                'potential_savings_kg': 15.0,  # Estimated monthly savings
                'difficulty': 'medium',
                'category_spend': category_spend.get(TransactionType.RIDE_SHARE, 0)
            })
            
        if category_spend.get(TransactionType.GROCERIES, 0) > 200:  # If spending > $200 on groceries
            opportunities.append({
                'category': 'food',
                'title': 'Buy Local Produce',
                'description': 'Choose locally-sourced fruits and vegetables to reduce transportation emissions',
                'potential_savings_kg': 8.0,
                'difficulty': 'easy',
                'category_spend': category_spend.get(TransactionType.GROCERIES, 0)
            })
            
        # Add more opportunity types as needed
            
        return opportunities
    
    @staticmethod
    def get_emission_reduction_tips(category: str) -> List[str]:
        """
        Get tips for reducing emissions in a specific category.
        
        Args:
            category: Transaction category
            
        Returns:
            List of tips
        """
        tips = {
            'transportation': [
                'Use public transportation when possible',
                'Carpool for work or events',
                'Consider walking or biking for short distances',
                'Choose direct flights when flying',
                'Maintain your vehicle for optimal fuel efficiency'
            ],
            'food': [
                'Reduce meat consumption, especially beef',
                'Buy seasonal and local produce',
                'Reduce food waste by planning meals',
                'Choose organic and sustainably sourced foods',
                'Bring reusable bags and containers when shopping'
            ],
            'shopping': [
                'Buy second-hand or refurbished items',
                'Choose products with minimal packaging',
                'Invest in quality items that last longer',
                'Support brands with sustainable practices',
                'Repair items instead of replacing them'
            ],
            'home': [
                'Switch to LED light bulbs',
                'Use a programmable thermostat',
                'Unplug electronics when not in use',
                'Wash clothes in cold water',
                'Improve home insulation'
            ]
        }
        
        # Return category-specific tips or general tips if category not found
        return tips.get(category, [
            'Track your spending to identify high-emission categories',
            'Set monthly reduction goals',
            'Offset unavoidable emissions through certified programs',
            'Share your sustainability journey with friends and family',
            'Stay informed about sustainable living practices'
        ])

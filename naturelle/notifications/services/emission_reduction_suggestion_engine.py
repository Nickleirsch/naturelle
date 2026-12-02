# Strategy Design Pattern Implementation
# Concrete strategy for generating emission-specific suggestions based on user's emission data.
# Analyzes user data against baselines to provide targeted reduction suggestions.

from .suggestion_engine import SuggestionEngine
from ..models import Suggestion, EmissionBaseline
import random

class EmissionReductionSuggestionEngine(SuggestionEngine):
    """
    Concrete implementation of SuggestionEngine for generating emission-specific suggestions.
    
    This strategy analyzes user's emission data against baseline values to identify
    categories where the user exceeds normal consumption. It then provides targeted
    suggestions for the most problematic emission categories.
    """
    
    def __init__(self, user_emission_data):
        """
        Initialize the engine with user's emission data.
        
        Args:
            user_emission_data: Dictionary mapping emission categories to values
        """
        self.user_emission_data = user_emission_data
        # Load baseline data for comparison
        self.baseline_data = {baseline.category: baseline.baseline_value 
                             for baseline in EmissionBaseline.objects.all()}
        self.exceeding_categories = []
        
        # Analyze which categories exceed baselines
        for category, value in self.user_emission_data.items():
            baseline = self.baseline_data.get(category, 0)
            if baseline > 0 and value > baseline:
                # Store category and ratio of excess (how many times over baseline)
                self.exceeding_categories.append((category, value / baseline))
        
        # Sort by severity (highest ratio first)
        self.exceeding_categories.sort(key=lambda x: x[1], reverse=True)

    def generate_suggestion(self, user=None):
        """
        Generate an emission-specific suggestion based on user's consumption patterns.
        
        Strategy:
        1. If user exceeds baselines, target the worst category first
        2. If no baselines exceeded, suggest for highest consumption category
        3. Random selection from category-specific suggestions
        
        Args:
            user: The user for whom to generate suggestions (optional)
            
        Returns:
            Suggestion object or None if no suitable suggestion found
        """
        if not self.user_emission_data:
            return None
            
        # No categories exceed baseline - suggest for highest consumption
        if not self.exceeding_categories:
            if self.user_emission_data:
                # Find category with highest absolute consumption
                highest_type = max(self.user_emission_data, key=self.user_emission_data.get)
                suggestions = list(Suggestion.objects.filter(type=highest_type))
                if suggestions:
                    return random.choice(suggestions)
            return None
            
        # Target the most problematic category (highest ratio over baseline)
        highest_category = self.exceeding_categories[0][0]
        suggestions = list(Suggestion.objects.filter(type=highest_category))
        
        if suggestions:
            return random.choice(suggestions)
        return None
    
    def get_all_exceeding_categories(self):
        """
        Get list of all categories that exceed their baselines.
        
        Returns:
            List of category names that exceed baseline values
        """
        return [item[0] for item in self.exceeding_categories]

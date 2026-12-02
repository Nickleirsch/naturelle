# Strategy Design Pattern Implementation
# Concrete strategy for generating general daily suggestions for users.
# Implements random selection with daily limits and avoids duplicate suggestions.

from .suggestion_engine import SuggestionEngine
from ..models import Suggestion, Notification
from django.utils import timezone
import random

class GeneralSuggestionEngine(SuggestionEngine):
    """
    Concrete implementation of SuggestionEngine for generating general daily suggestions.
    
    This strategy focuses on providing general eco-friendly tips and reminders
    that aren't specific to user's emission data. Implements daily limits
    and avoids sending duplicate suggestions on the same day.
    """
    
    def generate_suggestion(self, user=None):
        """
        Generate a general suggestion for the user, respecting daily limits.
        
        Rules:
        - Maximum 3 general suggestions per day per user
        - No duplicate suggestions on the same day
        - Random selection from available general suggestions
        
        Args:
            user: The user for whom to generate the suggestion
            
        Returns:
            Suggestion object or None if daily limit reached or no suggestions available
        """
        today = timezone.now().date()
        
        # Check if user has already received maximum daily general suggestions
        existing_count = Notification.objects.filter(
            user=user,
            suggestion__type='general',
            timestamp__date=today
        ).count()
        
        if existing_count >= 3:
            return None
            
        # Get suggestions already sent today to avoid duplicates
        existing_suggestions = Notification.objects.filter(
            user=user,
            suggestion__type='general',
            timestamp__date=today
        ).values_list('suggestion_id', flat=True)
        
        # Filter available suggestions excluding already sent ones
        available_suggestions = Suggestion.objects.filter(
            type='general'
        ).exclude(id__in=existing_suggestions)
        
        # Randomly select from available suggestions
        if available_suggestions:
            return random.choice(list(available_suggestions))
        return None

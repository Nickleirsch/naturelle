# Strategy Design Pattern Context Class
# Manages different suggestion generation strategies and handles notification creation.
# Provides a unified interface for generating suggestions regardless of the underlying strategy.

from .suggestion_engine import SuggestionEngine
from ..models import Suggestion, Notification
from django.utils import timezone
from datetime import timedelta
import random

class SuggestionManager:
    """
    Context class in the Strategy pattern that manages suggestion generation.
    
    This class encapsulates the complexity of working with different suggestion
    engines and provides a clean interface for generating and managing suggestions.
    It handles notification creation and cleanup of old notifications.
    """
    
    def __init__(self, engine: SuggestionEngine):
        """
        Initialize the manager with a specific suggestion generation strategy.
        
        Args:
            engine: A concrete implementation of SuggestionEngine
        """
        self.engine = engine

    def get_suggestion_for_user(self, user):
        """
        Generate a single suggestion for a user using the configured strategy.
        
        This method delegates to the strategy and handles notification creation
        if a suggestion is successfully generated.
        
        Args:
            user: The user for whom to generate a suggestion
            
        Returns:
            Suggestion object or None if no suggestion generated
        """
        suggestion = self.engine.generate_suggestion(user)
        if suggestion:
            # Create notification for the generated suggestion
            Notification.objects.create(user=user, suggestion=suggestion)
        return suggestion
    
    def generate_daily_suggestions(self, user):
        """
        Generate daily general suggestions for a user with cleanup of old notifications.
        
        This method:
        1. Cleans up old unread general notifications (older than 10 days)
        2. Checks if suggestions were already generated today
        3. Randomly selects and creates new suggestion notifications
        
        Args:
            user: The user for whom to generate daily suggestions
        """
        today = timezone.now().date()
        
        # Cleanup old unread general notifications to prevent accumulation
        ten_days_ago = today - timedelta(days=10)
        Notification.objects.filter(
            user=user,
            suggestion__type='general',
            is_read=False,
            timestamp__date__lt=ten_days_ago
        ).delete()
        
        # Check if user already has general suggestions for today
        existing_today = Notification.objects.filter(
            user=user,
            suggestion__type='general',
            timestamp__date=today
        ).count()
        
        if existing_today > 0:
            return  # Already generated suggestions today
            
        # Get all available general suggestions
        all_general_suggestions = list(Suggestion.objects.filter(type='general'))
        
        # Select up to 3 random suggestions to avoid overwhelming the user
        if len(all_general_suggestions) > 3:
            selected_suggestions = random.sample(all_general_suggestions, 3)
        else:
            selected_suggestions = all_general_suggestions
            
        # Create notifications for selected suggestions
        for suggestion in selected_suggestions:
            Notification.objects.create(user=user, suggestion=suggestion)

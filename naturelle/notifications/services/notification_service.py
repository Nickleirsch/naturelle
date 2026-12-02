from ..models import Notification, Suggestion, EmissionBaseline
from .emission_reduction_suggestion_engine import EmissionReductionSuggestionEngine
from .suggestion_manager import SuggestionManager
from django.utils import timezone
from django.db.models import Sum
from datetime import timedelta
import random
import calendar

class NotificationService:
    
    @staticmethod
    def send_notification(user, message):
        print(f"Notification sent to {user.username}: {message}")
    
    @staticmethod
    def mark_as_read(notification_id):
        """
        Mark a notification as read by its ID.
        
        Args:
            notification_id: The ID of the notification to mark as read
            
        Returns:
            bool: True if successful, False if notification not found
        """
        try:
            notification = Notification.objects.get(id=notification_id)
            notification.is_read = True
            notification.save()
            return True
        except Notification.DoesNotExist:
            return False
    
    @staticmethod
    def delete_notification(notification_id):
        """
        Delete a notification by its ID.
        
        Args:
            notification_id: The ID of the notification to delete
            
        Returns:
            bool: True if successful, False if notification not found
        """
        try:
            notification = Notification.objects.get(id=notification_id)
            notification.delete()
            return True
        except Notification.DoesNotExist:
            return False
            
    @staticmethod
    def generate_emission_notifications(user):
        """
        Generate personalized emission notifications based on user's consumption patterns.
        
        This method implements complex business logic for:
        1. Analyzing user's monthly emission data
        2. Comparing against baseline values
        3. Identifying problematic consumption categories
        4. Generating targeted suggestions for improvement
        
        Args:
            user: The user for whom to generate emission notifications
            
        Returns:
            List of tuples (category, message) for created suggestions
        """
        from emissions.models import LoggedEntry
        from django.db.models.functions import TruncDate
        
        print(f"DEBUG: Starting emission notification generation for user {user.username}")
        
        # Calculate current month date range
        today = timezone.now().date()
        start_of_month = today.replace(day=1)
        
        days_in_month = calendar.monthrange(today.year, today.month)[1]
        days_passed = max(min(today.day, days_in_month), 1)
        
        print(f"DEBUG: Current month: {start_of_month} to {today}, days passed: {days_passed}")
        
        # Check if user has any emission data at all
        all_user_emissions = LoggedEntry.objects.filter(user=user).count()
        print(f"DEBUG: User has {all_user_emissions} total emission entries")
        
        # Get current month's emission data aggregated by category
        month_emissions = LoggedEntry.objects.filter(
            user=user,
            timestamp__gte=start_of_month,
            timestamp__lte=timezone.now()
        ).values('category').annotate(
            total=Sum('emission')
        )
        
        print(f"DEBUG: Found {len(month_emissions)} emission categories this month")
        
        # Fallback: if no current month data but user has historical data
        if not month_emissions and all_user_emissions > 0:
            print("DEBUG: No emissions for current month, looking for most recent data")
            latest_emission = LoggedEntry.objects.filter(user=user).order_by('-timestamp').first()
            
            if latest_emission:
                # Use the most recent month with data
                latest_date = latest_emission.timestamp.date()
                latest_month_start = latest_date.replace(day=1)
                latest_month_end = (latest_month_start.replace(month=latest_month_start.month % 12 + 1, day=1) - timedelta(days=1)) if latest_month_start.month < 12 else latest_month_start.replace(year=latest_month_start.year + 1, month=1, day=1) - timedelta(days=1)
                
                print(f"DEBUG: Using most recent month: {latest_month_start} to {latest_month_end}")
                
                month_emissions = LoggedEntry.objects.filter(
                    user=user,
                    timestamp__gte=latest_month_start,
                    timestamp__lte=latest_month_end
                ).values('category').annotate(
                    total=Sum('emission')
                )
                
                days_passed = (latest_month_end - latest_month_start).days + 1
                print(f"DEBUG: Using {days_passed} days for the most recent month with data")
        
        if not month_emissions:
            print(f"DEBUG: No emissions found for user {user.username}")
            return None
        
        print(f"DEBUG: Month emissions data:")
        for item in month_emissions:
            print(f"  - {item['category']}: {item['total']} kg CO₂e")
        
        # Convert query results to dictionary for easier processing
        emissions_dict = {}
        for item in month_emissions:
            category = item['category']
            total = item['total']
            emissions_dict[category] = total
            print(f"DEBUG: Monthly total for {category}: {total:.2f} kg CO₂e/month")
        
        # Load baseline values for comparison
        baselines = EmissionBaseline.objects.all()
        
        if not baselines.exists():
            print(f"DEBUG: No baseline values found in database")
            return None  # Return early if no baselines exist
        
        print(f"DEBUG: Available baselines:")
        for baseline in baselines:
            print(f"  - {baseline.category}: {baseline.baseline_value} {baseline.unit}")
        
        # Identify categories that exceed baseline values
        exceeding_categories = []
        baseline_dict = {b.category: b.baseline_value for b in baselines}
        
        for category, value in emissions_dict.items():
            baseline = baseline_dict.get(category, 0)
            if baseline > 0 and value > baseline:
                exceeding_categories.append((category, value, baseline, value/baseline))
                print(f"DEBUG: {category} exceeds baseline: {value:.2f} > {baseline:.2f}")
        
        print(f"DEBUG: Exceeding categories for {user.username}:")
        if exceeding_categories:
            for cat, val, base, ratio in exceeding_categories:
                print(f"  - {cat}: {val:.2f} kg CO₂e (baseline: {base:.2f}) - {ratio:.2f}x over baseline")
        else:
            print("  None - all emissions are within baseline values")
                
        # Use Strategy pattern to generate targeted suggestions
        engine = EmissionReductionSuggestionEngine(emissions_dict)
        all_exceeding = [item[0] for item in exceeding_categories]
        
        print(f"DEBUG: Creating notifications for {len(all_exceeding)} exceeding categories: {all_exceeding}")
        suggestions_created = []
        
        # Create notifications for each category that exceeds baseline
        for category in all_exceeding:
            category_suggestions = list(Suggestion.objects.filter(type=category))
            
            if category_suggestions:
                # Use existing suggestion from database
                suggestion = random.choice(category_suggestions)
                Notification.objects.create(user=user, suggestion=suggestion)
                suggestions_created.append((category, suggestion.message))
                print(f"DEBUG: Created notification for {category}: {suggestion.message}")
            else:
                default_messages = {
                    'car': "Consider carpooling or using public transportation to reduce car emissions.",
                    'flight': "Try to consolidate trips and use video conferencing when possible to reduce flight emissions.",
                    'bus': "While buses are efficient, consider walking or cycling for short distances.",
                    'water': "Install water-efficient fixtures to reduce water consumption.",
                    'electricity': "Switch to energy-efficient appliances and turn off lights when not in use.",
                    'tshirt': "Buy quality clothing that lasts longer and consider second-hand options.",
                    'pant': "Choose sustainable fabric options when purchasing new pants.",
                    'shoe': "Look for shoes made from sustainable materials with longer lifespans."
                }
                
                message = default_messages.get(category, f"Try to reduce your {category} usage to lower emissions.")
                new_suggestion = Suggestion.objects.create(
                    type=category,
                    message=message
                )
                print(f"DEBUG: Created new suggestion for {category}: {message}")
                
                Notification.objects.create(user=user, suggestion=new_suggestion)
                suggestions_created.append((category, message))
        
        print(f"DEBUG: Created {len(suggestions_created)} notifications for exceeding categories")
        
        if not suggestions_created and emissions_dict:
            manager = SuggestionManager(engine)
            suggestion = manager.get_suggestion_for_user(user)
            
            if suggestion:
                print(f"DEBUG: Created fallback notification: {suggestion.type} - {suggestion.message}")
                suggestions_created.append((suggestion.type, suggestion.message))
        
        return suggestions_created

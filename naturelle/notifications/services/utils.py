from .general_suggestion_engine import GeneralSuggestionEngine
from .emission_reduction_suggestion_engine import EmissionReductionSuggestionEngine
from .suggestion_manager import SuggestionManager
from .notification_service import NotificationService
from emissions.models import LoggedEntry
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from notifications.models import Suggestion, Notification

def generate_login_suggestions_for_user(user):
    suggestion_manager = SuggestionManager(GeneralSuggestionEngine())
    suggestion_manager.generate_daily_suggestions(user)
    
    # Add pet reminder notification (Observer pattern)
    generate_pet_reminder_for_user(user)

def generate_daily_emissions_notifications():
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    # Calculate current month date range
    today = timezone.now().date()
    start_of_month = today.replace(day=1)
    
    # Find all users who have logged emissions this month
    users_with_emissions = LoggedEntry.objects.filter(
        timestamp__gte=start_of_month,
        timestamp__lte=today
    ).values_list('user', flat=True).distinct()
    
    # Generate notifications for each user with emission data
    for user_id in users_with_emissions:
        try:
            user = User.objects.get(id=user_id)
            # Use Service Layer to handle complex notification logic
            NotificationService.generate_emission_notifications(user)
            # Observer pattern - notify pet system of user activity
            generate_pet_reminder_for_user(user)
        except User.DoesNotExist:
            continue

def generate_pet_reminder_for_user(user):
    # Check if pet exists for this user
    try:
        from pet.models import Pet
        pet = Pet.objects.get(user=user)
        
        # Check if already sent pet reminder today (avoid spam)
        today = timezone.now().date()
        existing_reminder = Notification.objects.filter(
            user=user,
            suggestion__type='pet',
            timestamp__date=today,
            is_read=False
        ).exists()
        
        if not existing_reminder:
            pet_suggestion, created = Suggestion.objects.get_or_create(
                type='pet',
                defaults={
                    'message': f"Don't forget to check on your pet {pet.name} today! They miss you."
                }
            )
            
            # Create notification for the pet reminder
            Notification.objects.create(
                user=user,
                suggestion=pet_suggestion
            )
    except:
        pass

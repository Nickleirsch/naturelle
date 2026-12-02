from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_protect
from django.db.models import Sum  
from .models import Notification, Suggestion, EmissionBaseline
from emissions.models import LoggedEntry
import traceback
import sys

@login_required
def view_notifications(request):
    """
    Display all unread notifications for the current user.
    Orders notifications by timestamp (newest first).
    """
    user_notifications = Notification.objects.filter(
        user=request.user, 
        is_read=False
    ).order_by('-timestamp')
    
    return render(request, 'notifications/notifications.html', {
        'notifications': user_notifications
    })

@login_required
@csrf_protect
def mark_notification_as_read(request, notification_id):
    """
    Mark a specific notification as read for the current user.
    Uses POST method for data modification security.
    """
    if request.method == 'POST':
        notification = get_object_or_404(Notification, id=notification_id, user=request.user)
        notification.is_read = True
        notification.save()
        return redirect('notifications:view_notifications')
    
    return redirect('notifications:view_notifications')

@login_required
@csrf_protect
def delete_notification(request, notification_id):
    """
    Delete a specific notification for the current user.
    Uses POST method for data modification security.
    """
    if request.method == 'POST':
        notification = get_object_or_404(Notification, id=notification_id, user=request.user)
        notification.delete()
        return redirect('notifications:view_notifications')
    
    return redirect('notifications:view_notifications')

@login_required
def trigger_daily_suggestions(request):
    """
    Debug/testing endpoint that generates notifications for the current user.
    Supports query parameters: clear=1 (clear existing), debug=1 (show debug info).
    Combines multiple services to generate comprehensive notifications.
    """
    from .services.utils import generate_login_suggestions_for_user
    from .services.general_suggestion_engine import GeneralSuggestionEngine
    from .services.suggestion_manager import SuggestionManager
    from .services.notification_service import NotificationService
    
    # Setup custom logging for debugging
    import builtins
    real_print = builtins.print
    
    def logging_print(*args, **kwargs):
        real_print(*args, **kwargs)
        sys.stdout.flush()
    
    builtins.print = logging_print
    
    print("=== STARTING NOTIFICATION GENERATION ===")
    print(f"User: {request.user.username} (ID: {request.user.id})")
    
    # Clear existing notifications if requested
    if request.GET.get('clear', '0') == '1':
        count = Notification.objects.filter(user=request.user).count()
        Notification.objects.filter(user=request.user).delete()
        print(f"Cleared {count} existing notifications")
    
    general_count = Suggestion.objects.filter(type='general').count()
    print(f"Found {general_count} general suggestions in database")
    
    if general_count == 0:
        print("No general suggestions found. Creating defaults...")
        default_suggestions = [
            "Try walking or cycling for short trips instead of driving.",
            "Remember to turn off lights when not in use to save electricity.",
            "Consider taking a reusable water bottle with you instead of buying plastic bottles.",
            "Reduce your meat consumption to lower your carbon footprint.",
            "Consider using public transportation more often."
        ]
        for msg in default_suggestions:
            Suggestion.objects.create(type='general', message=msg)
        print(f"Created {len(default_suggestions)} default general suggestions")
    
    baseline_count = EmissionBaseline.objects.count()
    print(f"Found {baseline_count} baseline emission values")
    
    if baseline_count == 0:
        print("No baseline values found. Creating defaults...")
        from .services.notifications import _create_default_baselines
        _create_default_baselines()
        print("Default baseline values created")
    
    print("\n=== GENERATING GENERAL SUGGESTIONS ===")
    suggestion_manager = SuggestionManager(GeneralSuggestionEngine())
    suggestion_manager.generate_daily_suggestions(request.user)
    
    today_suggestions = Notification.objects.filter(
        user=request.user,
        suggestion__type='general',
        is_read=False
    ).count()
    print(f"User now has {today_suggestions} active general suggestions")
    
    print("\n=== GENERATING EMISSION NOTIFICATIONS ===")
    
    from django.utils import timezone
    from datetime import timedelta
    
    # Calculate current month emission data
    today = timezone.now().date()
    start_of_month = today.replace(day=1)
    
    month_emissions = LoggedEntry.objects.filter(
        user=request.user,
        timestamp__gte=start_of_month,
        timestamp__lte=today
    ).values('category').annotate(
        total=Sum('emission')
    )
    
    try:
        # Service layer handles complex emission notification logic
        NotificationService.generate_emission_notifications(request.user)
        
        # Generate pet notification
        print("\n=== GENERATING PET NOTIFICATION ===")
        try:
            from pet.models import Pet
            pet, created = Pet.objects.get_or_create(user=request.user)
            
            pet_suggestion, created = Suggestion.objects.get_or_create(
                type='pet',
                defaults={
                    'message': f"Don't forget to check on your pet {pet.name} today! They miss you."
                }
            )
            
            # Create notification if doesn't exist
            pet_notification, created = Notification.objects.get_or_create(
                user=request.user,
                suggestion=pet_suggestion,
                is_read=False,
                defaults={'timestamp': timezone.now()}
            )
            
            if created:
                print(f"Created pet notification: {pet_suggestion.message}")
            else:
                print(f"Pet notification already exists: {pet_suggestion.message}")
                
            print(f"Current pet emotion for {request.user.username}: {pet.emotion}%")
                
        except ImportError:
            print("Pet module not found, skipping pet notification")
        except Exception as e:
            print(f"Error generating pet notification: {str(e)}")
        
        final_count = Notification.objects.filter(user=request.user, is_read=False).count()
        print(f"\nFinal notification count: {final_count}")
        
    except Exception as e:
        print(f"ERROR generating notifications: {str(e)}")
        print(traceback.format_exc())
    
    builtins.print = real_print
    
    # Debug mode - show detailed information
    if request.GET.get('debug', '0') == '1':
        all_notifications = Notification.objects.filter(user=request.user, is_read=False)
        notification_list = [f"{n.id}: {n.suggestion.type} - {n.suggestion.message}" for n in all_notifications]
        
        emission_data = LoggedEntry.objects.filter(user=request.user).values('category', 'emission', 'timestamp')[:10]
        
        # Generate debug HTML response
        debug_html = f"""
        <html>
        <head><title>Debug Output</title></head>
        <body>
            <h1>Debug Output</h1>
            <h2>User: {request.user.username}</h2>
            
            <h3>Notifications ({all_notifications.count()}):</h3>
            <ul>{"".join(f"<li>{n}</li>" for n in notification_list)}</ul>
            
            <h3>Recent Emissions:</h3>
            <ul>{"".join(f"<li>{e['category']}: {e['emission']} kg CO₂e ({e['timestamp']})</li>" for e in emission_data)}</ul>
            
            <p><a href="{request.path}">Back to Notifications</a></p>
        </body>
        </html>
        """
        return HttpResponse(debug_html)
    
    return redirect('notifications:view_notifications')
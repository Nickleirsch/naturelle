from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.shortcuts import render
from django.contrib.auth import get_user_model
from .services.analytics_manager import AnalyticsManager

# Get the custom User model
User = get_user_model()

# Singleton instance of AnalyticsManager
analytics_manager = AnalyticsManager()

@staff_member_required
def analytics_dashboard(request):
    #  Renders the main admin analytics dashboard view.

    ## Number of days to include in report, default to 30
    days = int(request.GET.get('days', 30))
    # Generate system-wide report
    report_data = analytics_manager.generateSystemReport(days)
    
    context = {
        'days': days,
        'total_users': report_data['total_users'],
        'total_emissions': report_data['total_emissions'],
        'start_date': report_data['start_date'],
        'end_date': report_data['end_date'],
    }

    # Render the analytics dashboard template with gathered data
    return render(request, 'admin/analytics_dashboard.html', context)

@staff_member_required
def daily_active_users_data(request):
    # API endpoint for daily active users chart data
    days = int(request.GET.get('days', 30))
    data = analytics_manager.get_daily_active_users(days)
    return JsonResponse(data)

@staff_member_required
def total_users_data(request):
    # API endpoint for total users chart data
    days = int(request.GET.get('days', 30))
    data = analytics_manager.get_total_users_data(days)
    return JsonResponse(data)

@staff_member_required
def carbon_emissions_data(request):
    # API endpoint for carbon emissions chart data
    days = int(request.GET.get('days', 30))
    data = analytics_manager.get_carbon_emissions_data(days)
    return JsonResponse(data)



from datetime import datetime
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Sum

from carbonAPI.models import CarbonAPI
from carbonAPI.services.carbonAPI_adapter import CarbonAPIAdapter
from .models import LoggedEntry
from .services.emission_factory import EmissionSourceFactory
from .services.logging.add_log_command import AddLogCommand
from .services.logging.delete_log_command import DeleteLogCommand
from .services.logging.entry_logger import EntryLogger


@login_required
def log_emission(request):
    if request.method == "POST":
        emission_type = request.POST.get("type")
        try:
            kwargs = {}

            if emission_type in ("car", "bus"):
                kwargs["distance"] = float(request.POST.get("distance", 0))
                kwargs["passengers"] = int(request.POST.get("passengers", 0))
            elif emission_type == "flight":
                kwargs["source_iata"] = request.POST.get("source", "").split(' ')[0]
                kwargs["destination_iata"] = request.POST.get("destination", "").split(' ')[0]
            elif emission_type == "electricity":
                kwargs["kwh"] = float(request.POST.get("kwh", 0))
            elif emission_type == "water":
                kwargs["volume"] = float(request.POST.get("volume", 0))
            elif emission_type == "tshirt":
                kwargs["weight_grams"] = float(request.POST.get("weight_grams", 0))
            elif emission_type == "pant":
                kwargs["quantity"] = int(request.POST.get("quantity", 0))
            elif emission_type == "shoes":
                kwargs["quantity"] = int(request.POST.get("quantity", 0))

            # Create emission source object
            source_instance = EmissionSourceFactory.createEmissionSource(emission_type, **kwargs)

            # Call API using adapter
            carbon_api = CarbonAPI.objects.first()
            adapter = CarbonAPIAdapter(carbon_api)
            print("Calculating CO2 emission for:", source_instance)
            co2_value, co2_unit = adapter.calculate_emission(source_instance)
            print(f"CO2 Emission: {co2_value} {co2_unit}")

            # 2. Log the entry
            entry_logger = EntryLogger()
            add_command = AddLogCommand(
                emission_source=emission_type,
                emission=co2_value,
                user=request.user,
                category=emission_type
            )
            logged_entry = entry_logger.add_entry(add_command)

            return JsonResponse({
                "emission": co2_value,
                "unit": co2_unit,
                "logged": True,
                "entry_id": logged_entry.id  # return ID if you want to reference the entry
            })

        except Exception as e:
            return JsonResponse({"error": str(e)})

    return render(request, "log_emission.html")

@login_required
def monitor_emission(request):
    time_filter = request.GET.get('time_filter', 'total')
    category = request.GET.get('category', None)
    emission_source = request.GET.get('emission_source', None)
    
    # Add current year and month for default values
    current_year = datetime.now().year
    current_month = datetime.now().month
    
    context = {
        'time_filter': time_filter,
        'selected_category': category,
        'selected_emission_source': emission_source,
        'current_year': current_year,
        'current_month': current_month,
    }
    
    # Time filter parameters
    year = None
    month = None
    if time_filter == 'month':
        year = int(request.GET.get('year', current_year))
        month = int(request.GET.get('month', current_month))
        context['selected_year'] = year
        context['selected_month'] = month
    
    # Get available months for dropdown
    months = LoggedEntry.objects.filter(user=request.user).dates('timestamp', 'month')
    context['available_months'] = [{'year': date.year, 'month': date.month, 'name': date.strftime('%B %Y')} 
            for date in months]
    
    # Get data based on filters
    if category and emission_source:
        # Show detailed entries for a specific subcategory
        if time_filter == 'month' and year and month:
            entries = LoggedEntry.objects.filter(
                user=request.user,
                category=category,
                timestamp__year=year,
                timestamp__month=month
            ).order_by('-timestamp')
        else:
            entries = LoggedEntry.objects.filter(
                user=request.user,
                category=category
            ).order_by('-timestamp')
            
        context['entries'] = entries
        context['total'] = sum(e.emission for e in entries)
        context['view_type'] = 'entries'
        
    elif category:
        # This branch should no longer be needed since we always include emission_source,
        # but keeping it for backward compatibility
        if time_filter == 'month' and year and month:
            entries = LoggedEntry.objects.filter(
                user=request.user,
                category=category,
                timestamp__year=year,
                timestamp__month=month
            ).order_by('-timestamp')
        else:
            entries = LoggedEntry.objects.filter(
                user=request.user,
                category=category
            ).order_by('-timestamp')
            
        context['entries'] = entries
        context['total'] = sum(e.emission for e in entries)
        context['view_type'] = 'entries'
        context['selected_emission_source'] = category  # Set emission_source same as category
        
    else:
        # Show main categories summary
        if time_filter == 'month' and year and month:
            category_data = LoggedEntry.objects.filter(
                user=request.user,
                timestamp__year=year,
                timestamp__month=month
            ).values('category').annotate(total=Sum('emission')).order_by('-total')
        else:
            category_data = LoggedEntry.objects.filter(
                user=request.user
            ).values('category').annotate(total=Sum('emission')).order_by('-total')
            
        context['categories'] = category_data
        context['view_type'] = 'categories'
    
    # Calculate total emissions
    if time_filter == 'month' and year and month:
        total_emissions = LoggedEntry.objects.filter(
            user=request.user,
            timestamp__year=year,
            timestamp__month=month
        ).aggregate(total=Sum('emission'))['total'] or 0
    else:
        total_emissions = LoggedEntry.objects.filter(
            user=request.user
        ).aggregate(total=Sum('emission'))['total'] or 0
        
    context['total_emissions'] = total_emissions
        
    return render(request, "monitor_emission.html", context)

@login_required
def delete_entry(request, entry_id):
    if request.method == 'POST':
        # Check that the entry belongs to the logged-in user
        entry = get_object_or_404(LoggedEntry, id=entry_id, user=request.user)

        # Use your command pattern to delete the entry
        delete_command = DeleteLogCommand(entry_id=entry.id)
        logger = EntryLogger()
        deleted_entry = logger.delete_entry(delete_command)

        if deleted_entry:
            messages.success(request, "Entry deleted successfully.")
        else:
            messages.error(request, "Failed to delete the entry.")

    # Redirect back to the emissions monitoring page preserving filters if possible
    referer = request.META.get('HTTP_REFERER', 'emissions:monitor_emission')
    
    # If user is navigating away from emissions app, clear messages to prevent them from appearing elsewhere
    if 'emissions' not in referer:
        # Clear messages if redirecting outside emissions app
        list(messages.get_messages(request))
    
    return redirect(referer)

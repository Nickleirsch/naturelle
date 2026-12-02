from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect
from django.contrib import messages
from carbonAPI.models import CarbonAPI


@staff_member_required
def update_api_key(request):
    # Get or create the API key record (assuming only one)
    api_record, created = CarbonAPI.objects.get_or_create(name="Climatiq")

    # POST request to update the API key
    if request.method == 'POST':
        new_key = request.POST.get('api_key', '').strip()
        if new_key:
            api_record.api_key = new_key
            api_record.save()
            messages.success(request, 'API key updated successfully!')
            return redirect('carbonAPI:update_api_key')
        else:
            messages.error(request, 'Please enter a valid API key.')

    context = {
        'api_key': api_record.api_key,
    }
    return render(request, 'admin/update_api_key.html', context)
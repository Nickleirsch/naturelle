from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
from .models import Pet
from pet.services.observers import PetObserver
import logging

logger = logging.getLogger(__name__)

@login_required
def view_pet(request):
    logger.info(f"User {request.user.username} is viewing their pet")
    
    # Trigger daily check-in (levels up pet and gives emotion bonus if first visit of day)
    pet = PetObserver.on_daily_check(request.user)
    
    # Get fresh pet data after potential updates
    pet = Pet.objects.get(user=request.user)
    
    logger.info(f"Pet mood: {pet.get_mood()} (emotion: {pet.emotion})")
    
    return render(request, 'pet/pet_view.html', {
        'pet': pet,
        'mood': pet.get_mood(),
    })

@login_required
@csrf_protect
def rename_pet(request):
    if request.method == 'POST':
        new_name = request.POST.get('pet_name', '').strip()
        if new_name:
            pet, created = Pet.objects.get_or_create(user=request.user)
            pet.name = new_name
            pet.save()
            return JsonResponse({'success': True, 'name': new_name})
        return JsonResponse({'success': False, 'error': 'Name cannot be empty'})
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

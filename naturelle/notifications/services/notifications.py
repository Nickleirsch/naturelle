from .suggestion_engine import SuggestionEngine
from .general_suggestion_engine import GeneralSuggestionEngine
from .emission_reduction_suggestion_engine import EmissionReductionSuggestionEngine
from .suggestion_manager import SuggestionManager
from .notification_service import NotificationService
from ..models import EmissionBaseline

def _create_default_baselines():
    """Create default baseline emission values if none exist"""
    default_baselines = [
        ('car', 2.3, 'kg CO₂e', 'Average daily car emissions'),
        ('flight', 0.5, 'kg CO₂e', 'Average daily flight emissions'),
        ('bus', 0.2, 'kg CO₂e', 'Average daily bus emissions'),
        ('water', 0.1, 'kg CO₂e', 'Average daily water emissions'),
        ('electricity', 1.5, 'kg CO₂e', 'Average daily electricity emissions'),
        ('tshirt', 0.05, 'kg CO₂e', 'Average daily clothing emissions'),
        ('pant', 0.05, 'kg CO₂e', 'Average daily clothing emissions'),
        ('shoe', 0.02, 'kg CO₂e', 'Average daily footwear emissions'),
    ]
    
    for category, value, unit, description in default_baselines:
        EmissionBaseline.objects.get_or_create(
            category=category,
            defaults={
                'baseline_value': value,
                'unit': unit,
                'description': description
            }
        )
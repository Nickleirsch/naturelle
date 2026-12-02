#!/usr/bin/env python
import os
import sys
import django

# Set up Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'naturelle.settings')
django.setup()

from notifications.models import EmissionBaseline

# Define baseline data
BASELINE_DATA = [
    {
        'category': 'car',
        'baseline_value': 2.5,  # Average daily car emissions in kg CO2e
        'description': 'Average daily carbon emissions from car usage'
    },
    {
        'category': 'bus',
        'baseline_value': 1.2,  # Average daily bus emissions in kg CO2e
        'description': 'Average daily carbon emissions from bus usage'
    },
    {
        'category': 'flight',
        'baseline_value': 50.0,  # Typical short flight emissions in kg CO2e
        'description': 'Average carbon emissions from a short flight'
    },
    {
        'category': 'water',
        'baseline_value': 0.8,  # Average daily water usage emissions in kg CO2e
        'description': 'Average daily carbon emissions from water usage'
    },
    {
        'category': 'electricity',
        'baseline_value': 3.2,  # Average daily electricity emissions in kg CO2e
        'description': 'Average daily carbon emissions from electricity usage'
    },
    {
        'category': 'tshirt',
        'baseline_value': 5.0,  # Per t-shirt emissions in kg CO2e
        'description': 'Average carbon emissions from a t-shirt purchase'
    },
    {
        'category': 'pant',
        'baseline_value': 8.0,  # Per pants emissions in kg CO2e
        'description': 'Average carbon emissions from a pants purchase'
    },
    {
        'category': 'shoe',
        'baseline_value': 12.0,  # Per shoe emissions in kg CO2e
        'description': 'Average carbon emissions from a shoe purchase'
    },
]

def run():
    """Load baseline emission data"""
    print("Loading emission baseline data...")
    
    for item in BASELINE_DATA:
        EmissionBaseline.objects.update_or_create(
            category=item['category'],
            defaults={
                'baseline_value': item['baseline_value'],
                'description': item['description']
            }
        )
    
    print(f"Loaded {len(BASELINE_DATA)} baseline emission values.")

if __name__ == "__main__":
    run()

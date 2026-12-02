#!/usr/bin/env python
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'naturelle.settings')
django.setup()

from notifications.services.utils import generate_daily_emissions_notifications

def run():
    print("Generating daily emissions notifications...")
    generate_daily_emissions_notifications()
    print("Done.")

if __name__ == "__main__":
    run()

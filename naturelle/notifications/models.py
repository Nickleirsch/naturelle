from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Suggestion(models.Model):
    SUGGESTION_TYPES = [
        ('car', 'Car'),
        ('flight', 'Flight'),
        ('bus', 'Bus'),
        ('water', 'Water'),
        ('electricity', 'Electricity'),
        ('tshirt', 'Tshirt'),
        ('pant', 'Pant'),
        ('shoe', 'Shoe'),
        ('general', 'General'),
        ('pet', 'Pet'),  
    ]
    type = models.CharField(max_length=50, choices=SUGGESTION_TYPES)
    message = models.TextField()

    def __str__(self):
        return f"{self.type} - {self.message[:30]}"

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    suggestion = models.ForeignKey(Suggestion, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False) 

    def __str__(self):
        return f"Notification for {self.user.username} - {self.suggestion.type}"

class EmissionBaseline(models.Model):
    """Baseline average consumption for each emission category"""
    EMISSION_TYPES = [
        ('car', 'Car'),
        ('flight', 'Flight'),
        ('bus', 'Bus'),
        ('water', 'Water'),
        ('electricity', 'Electricity'),
        ('tshirt', 'Tshirt'),
        ('pant', 'Pant'),
        ('shoe', 'Shoe'),
    ]
    category = models.CharField(max_length=50, choices=EMISSION_TYPES, unique=True)
    baseline_value = models.FloatField(help_text="Average daily emission value in kg CO₂e")
    unit = models.CharField(max_length=20, default="kg CO₂e")
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.category} - {self.baseline_value} {self.unit}"
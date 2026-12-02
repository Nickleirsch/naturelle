from django.db import models
from django.conf import settings

class LoggedEntry(models.Model):
    emission_source = models.CharField(max_length=100)
    emission = models.FloatField()
    timestamp = models.DateTimeField()
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='logged_entries')
    category = models.CharField(
        max_length=100,
        choices=[
            ('car', 'Car'),
            ('flight', 'Flight'),
            ('bus', 'Bus'),
            ('water', 'Water'),
            ('electricity', 'Electricity'),
            ('tshirt', 'Tshirt'),
            ('pant', 'Pant'),
            ('shoe', 'Shoe'),
        ]
    )

    def __str__(self):
        return f"{self.user.username} - {self.emission_source} - {self.timestamp}"
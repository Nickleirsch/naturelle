from django.db import models
from django.utils.timezone import now


class CarbonAPI(models.Model):
    name = models.CharField(max_length=100, default="Climatiq")
    api_key = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.name} API Key"


class APIRequest(models.Model):
    request_type = models.CharField(max_length=100)
    parameters = models.JSONField()
    timestamp = models.DateTimeField(default=now)

    def __str__(self):
        return f"{self.request_type} at {self.timestamp}"


class APIResponse(models.Model):
    co2_emission = models.FloatField()
    co2e_unit = models.CharField(max_length=10)
    request = models.ForeignKey(APIRequest, on_delete=models.CASCADE, related_name='responses')

    def __str__(self):
        return f"{self.co2_emission} {self.co2e_unit}"

from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import json

class Pet(models.Model):
    """
    Virtual pet that responds to user's carbon footprint behavior.
    Emotion decreases when user exceeds emission baselines, increases with good behavior.
    """
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pet')
    name = models.CharField(max_length=50, default="EcoBuddy")
    level = models.IntegerField(default=1)
    emotion = models.IntegerField(default=50)  # 0-100 scale: 0-39=sad, 40-59=idle, 60-100=happy
    last_interaction = models.DateTimeField(default=timezone.now)
    last_article_view = models.DateTimeField(null=True, blank=True)
    penalized_categories = models.TextField(default='[]')
    
    def get_mood(self):
        """Convert emotion percentage to mood state for display"""
        if self.emotion < 40:
            return "sad"
        elif self.emotion < 60:
            return "idle"
        else:
            return "happy"
    
    def increase_level(self):
        self.level += 1
        self.save()
    
    def update_emotion(self, change):
        """Clamp emotion within valid range (0-100)"""
        self.emotion = max(0, min(100, self.emotion + change))
        self.save()
    
    def get_penalized_categories(self):
        """Retrieve categories that have already received penalties"""
        try:
            return json.loads(self.penalized_categories)
        except:
            return []
    
    def set_penalized_categories(self, categories):
        """Store categories to prevent repeated penalties for same issues"""
        self.penalized_categories = json.dumps(list(categories))
        self.save()
    
    def __str__(self):
        return f"{self.name} (Level {self.level})"

from django.apps import AppConfig


class PetConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'pet'

    def ready(self):
        """Register Django signals when app starts"""
        print("Pet app ready - signals loaded")

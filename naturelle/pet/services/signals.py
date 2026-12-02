from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from emissions.models import LoggedEntry
from pet.services.observers import PetObserver
import logging

logger = logging.getLogger(__name__)

@receiver(post_save, sender=LoggedEntry)
def on_emission_logged(sender, instance, created, **kwargs):
    """Django signal: Responds to new emission entries to update pet state"""
    try:
        if created:  # Only respond to newly created entries
            logger.info(f"Emission logged by {instance.user.username}: {instance.emission} for {instance.category}")
            
            # Trigger observer pattern methods
            PetObserver.on_activity_logged(instance.user, instance.category)
            PetObserver.update_pet_emotion(instance.user)
            
            logger.info(f"Pet observer updated for user {instance.user.username}")
    except Exception as e:
        logger.error(f"Error in pet observer signal: {str(e)}")

@receiver(post_delete, sender=LoggedEntry)
def on_emission_deleted(sender, instance, **kwargs):
    """Django signal: Recalculates pet emotion when emission data is deleted"""
    try:
        logger.info(f"Emission deleted by {instance.user.username}: {instance.emission} for {instance.category}")
        
        PetObserver.update_pet_emotion(instance.user, from_deletion=True)
        
        logger.info(f"Pet emotion recalculated for user {instance.user.username} after emission deletion")
    except Exception as e:
        logger.error(f"Error in pet observer signal for deletion: {str(e)}")

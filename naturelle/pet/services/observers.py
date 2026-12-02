from django.utils import timezone
from django.db.models import Sum
from datetime import timedelta
from notifications.models import EmissionBaseline
from emissions.models import LoggedEntry
from pet.models import Pet
import logging


logger = logging.getLogger(__name__)

# Observer Design Pattern
# Observer to handle pet-related events
class PetObserver:
    @staticmethod
    def on_activity_logged(user, emission_category=None):
        """Triggered when user logs any emission activity"""
        pet, created = Pet.objects.get_or_create(user=user)
        pet.last_interaction = timezone.now()
        pet.save()
        
        logger.info(f"Activity logged for {user.username}'s pet")
        
        # Level up every 10 logged emissions (gamification reward)
        emission_count = LoggedEntry.objects.filter(user=user).count()
        if emission_count > 0 and emission_count % 10 == 0:
            logger.info(f"Leveling up {user.username}'s pet to level {pet.level + 1}")
            pet.increase_level()
        
        return pet

    @staticmethod
    def on_daily_check(user):
        """Rewards user for checking on their pet daily"""
        pet, created = Pet.objects.get_or_create(user=user)
        
        last_interaction_date = pet.last_interaction.date()
        today = timezone.now().date()
        
        # Only reward first visit of the day to encourage daily engagement
        if last_interaction_date < today:
            logger.info(f"Daily check-in: Leveling up {user.username}'s pet to level {pet.level + 1}")
            pet.increase_level()
            pet.update_emotion(10)  # Daily check-in bonus
            logger.info(f"{user.username} checked on their pet on a new day, emotion increased to {pet.emotion}")
        else:
            logger.info(f"{user.username} already checked their pet today, no additional emotion increase")
        
        pet.last_interaction = timezone.now()
        pet.save()
        return pet
    
    @staticmethod
    def update_pet_emotion(user, **kwargs):
        """
        Core emotion calculation based on emission patterns vs. baselines.
        
        Logic:
        - Compare user's 30-day average emissions per category against baselines
        - Penalize for exceeding baselines
        - Reward improvements in emission patterns
        - Recovery mechanism for pets that are sad but improving
        """
        logger.info(f"Updating pet emotion for {user.username}")
        
        pet, created = Pet.objects.get_or_create(user=user, defaults={'emotion': 50})
        logger.info(f"Current pet status: Emotion={pet.emotion}%, Mood={pet.get_mood()}")
        
        # Track which categories were already penalized to avoid double penalties
        previously_penalized = set(pet.get_penalized_categories())
        logger.info(f"Previously penalized categories: {previously_penalized}")
        
        # Get emission baselines for comparison
        baselines = {b.category: b.baseline_value for b in EmissionBaseline.objects.all()}
        if not baselines:
            logger.warning("No emission baselines found, can't calculate pet emotion properly")
            return pet
            
        # Calculate 30-day average emissions per category
        today = timezone.now().date()
        thirty_days_ago = today - timedelta(days=30)
        
        exceeding_categories = 0
        current_exceeding = set()
        category_emissions = {}
        
        for category, baseline in baselines.items():
            emissions = LoggedEntry.objects.filter(
                user=user,
                category=category,
                timestamp__gte=thirty_days_ago
            )
            
            if emissions.exists():
                total = emissions.aggregate(total=Sum('emission'))['total'] or 0
                days_with_data = emissions.values('timestamp__date').distinct().count()
                if days_with_data > 0:
                    daily_avg = total / days_with_data
                    category_emissions[category] = daily_avg
                    
                    if daily_avg > baseline:
                        exceeding_categories += 1
                        current_exceeding.add(category)
                        logger.info(f"Category {category} exceeds baseline: {daily_avg:.2f} > {baseline:.2f}")
        
        # Apply penalties/rewards based on emission patterns
        emotion_change = 0
        
        # New categories exceeding baseline get penalties
        new_exceeding = current_exceeding - previously_penalized
        no_longer_exceeding = previously_penalized - current_exceeding
        
        if new_exceeding:
            logger.info(f"New exceeding categories: {new_exceeding}")
            previously_penalized.update(new_exceeding)
            pet.set_penalized_categories(previously_penalized)
            
            # Scaled penalties based on severity
            new_total_exceeding = len(current_exceeding)
            if new_total_exceeding >= 6:
                emotion_change -= 60  # Major environmental impact
                logger.info(f"Major penalty: {new_total_exceeding} categories exceed baseline, -60% emotion")
            elif new_total_exceeding >= 3:
                emotion_change -= 30  # Moderate impact
                logger.info(f"Minor penalty: {new_total_exceeding} categories exceed baseline, -30% emotion")
        
        # Reward genuine improvements (not from data deletion)
        if no_longer_exceeding:
            logger.info(f"Categories no longer exceeding: {no_longer_exceeding}")
            updated_penalized = previously_penalized - no_longer_exceeding
            pet.set_penalized_categories(updated_penalized)
            
            from_deletion = kwargs.get('from_deletion', False)
            give_improvement_bonus = (len(current_exceeding) < len(previously_penalized))
            
            if from_deletion:
                logger.info("No emotion boost given - change was due to deletion")
            elif give_improvement_bonus:
                improvement_boost = min(10, 5 * len(no_longer_exceeding))
                emotion_change += improvement_boost
                logger.info(f"Improvement boost: +{improvement_boost}% emotion for fixing {len(no_longer_exceeding)} categories")
        
        # Neglect penalty for not checking on pet
        last_interaction_date = pet.last_interaction.date()
        days_without_check = (today - last_interaction_date).days
        if days_without_check >= 1:
            interaction_penalty = min(50, days_without_check * 10)  # Max 50% penalty
            emotion_change -= interaction_penalty
            logger.info(f"Interaction penalty: {days_without_check} day(s) without check, -{interaction_penalty}% emotion")
        
        # Recovery mechanism: sad pet with <3 exceeding categories gets boost to idle
        logger.info(f"Checking recovery condition: exceeding_categories={len(current_exceeding)}, current_mood={pet.get_mood()}")
        
        if len(current_exceeding) < 3 and pet.get_mood() == "sad":
            old_emotion = pet.emotion
            pet.emotion = max(pet.emotion, 50)  # Boost to at least idle mood
            pet.save()
            
            logger.info(f"🌟 RECOVERY APPLIED: Pet was sad with {old_emotion}% emotion but has fewer than 3 exceeding categories. Increased to {pet.emotion}%")
            return pet
        else:
            if len(current_exceeding) >= 3:
                logger.info("Recovery not applied: Too many exceeding categories")
            if pet.get_mood() != "sad":
                logger.info(f"Recovery not applied: Pet is not sad (current mood: {pet.get_mood()})")
        
        # Apply calculated emotion changes
        if emotion_change != 0:
            old_emotion = pet.emotion
            pet.update_emotion(emotion_change)
            logger.info(f"Pet emotion changed from {old_emotion} to {pet.emotion} ({emotion_change:+})")
        else:
            logger.info(f"No change to pet emotion (currently {pet.emotion})")
        
        return pet
    
    @staticmethod
    def on_article_viewed(user):
        """Called when a user views an article. Awards bonus once per calendar day (midnight-to-midnight)."""
        if not user.is_authenticated:
            return False

        pet, created = Pet.objects.get_or_create(user=user)
        now = timezone.now()
        today = now.date()
        last_view = pet.last_article_view.date() if pet.last_article_view else None

        if last_view != today:
            pet.emotion = min(100, pet.emotion + 20)
            pet.last_article_view = now
            pet.save()
            return True
        else:
            return False

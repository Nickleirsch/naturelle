from typing import List, Optional
from emissions.models import LoggedEntry
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db.models import Sum

from emissions.services.logging.add_log_command import AddLogCommand
from emissions.services.logging.delete_log_command import DeleteLogCommand

User = get_user_model()


# EntryLogger Service
class EntryLogger:
    def __init__(self):
        self.entries: List[LoggedEntry] = []

    def add_entry(self, command: AddLogCommand) -> LoggedEntry:
        # Create an entry using the command
        entry = LoggedEntry.objects.create(
            emission_source=command.emission_source,
            emission=command.emission,
            user=command.user,
            category=command.category,
            timestamp=timezone.now()
        )

        # Update the pet status (this is a backup in case signals don't work)
        try:
            from pet.services.observers import PetObserver
            PetObserver.on_activity_logged(command.user, command.category)
            PetObserver.update_pet_emotion(command.user)
        except ImportError:
            # Pet module might not be available, ignore
            pass

        return entry

    def delete_entry(self, command: DeleteLogCommand) -> Optional[LoggedEntry]:
        entry = command.execute()
        if entry in self.entries:
            self.entries.remove(entry)
        return entry

    def get_entries_by_month(self, user: User, year: int, month: int) -> List[LoggedEntry]:
        # Retrieve entries for a specific month for a user
        return LoggedEntry.objects.filter(
            user=user,
            timestamp__year=year,
            timestamp__month=month
        ).order_by('timestamp')

    def get_entries_by_category(self, user: User, category: str) -> List[LoggedEntry]:
        # Retrieve entries for a specific category for a user
        return LoggedEntry.objects.filter(
            user=user,
            category=category
        ).order_by('timestamp')

    def get_entries_by_category_and_month(self, user: User, category: str, year: int, month: int) -> List[LoggedEntry]:
        # Retrieve entries for a specific category and month for a user
        return LoggedEntry.objects.filter(
            user=user,
            category=category,
            timestamp__year=year,
            timestamp__month=month
        ).order_by('timestamp')

    def get_total_emissions(self, user: User) -> float:
        # Get total emissions for a user
        result = LoggedEntry.objects.filter(user=user).aggregate(total=Sum('emission'))
        return result['total'] or 0.0

    def get_total_emissions_by_month(self, user: User, year: int, month: int) -> float:
        # Get total emissions for a user for a specific month
        result = LoggedEntry.objects.filter(
            user=user,
            timestamp__year=year,
            timestamp__month=month
        ).aggregate(total=Sum('emission'))
        return result['total'] or 0.0

    def get_total_emissions_by_category(self, user: User, category: str) -> float:
        # Get total emissions for a user for a specific category
        result = LoggedEntry.objects.filter(
            user=user,
            category=category
        ).aggregate(total=Sum('emission'))
        return result['total'] or 0.0

    def get_total_emissions_by_category_and_month(self, user: User, category: str, year: int, month: int) -> float:
        # Get total emissions for a user for a specific category and month
        result = LoggedEntry.objects.filter(
            user=user,
            category=category,
            timestamp__year=year,
            timestamp__month=month
        ).aggregate(total=Sum('emission'))
        return result['total'] or 0.0
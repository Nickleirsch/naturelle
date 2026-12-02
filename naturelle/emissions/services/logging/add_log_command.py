from django.utils import timezone
from django.contrib.auth import get_user_model

from emissions.models import LoggedEntry
from emissions.services.logging.log_command import LogCommand

User = get_user_model()

# AddLogCommand implementation
class AddLogCommand(LogCommand):
    def __init__(self, emission_source: str, emission: float, user: User, category: str):
        self.emission_source = emission_source
        self.emission = emission
        self.user = user
        self.category = category

    def execute(self) -> LoggedEntry:
        entry = LoggedEntry.objects.create(
            emission_source=self.emission_source,
            emission=self.emission,
            user=self.user,
            category=self.category,
            timestamp=timezone.now()
        )
        return entry

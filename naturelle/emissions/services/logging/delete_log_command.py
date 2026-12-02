from typing import Optional

from emissions.models import LoggedEntry
from emissions.services.logging.log_command import LogCommand


# DeleteLogCommand implementation
class DeleteLogCommand(LogCommand):
    def __init__(self, entry_id: int):
        self.entry_id = entry_id

    def execute(self) -> Optional[LoggedEntry]:
        try:
            entry = LoggedEntry.objects.get(id=self.entry_id)
            entry.delete()
            return entry
        except LoggedEntry.DoesNotExist:
            return None
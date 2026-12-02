from abc import ABC, abstractmethod
from typing import Optional

from emissions.models import LoggedEntry


# LogCommand interface
class LogCommand(ABC):
    @abstractmethod
    def execute(self) -> Optional[LoggedEntry]:
        pass
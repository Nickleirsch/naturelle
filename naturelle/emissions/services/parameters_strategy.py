from abc import ABC, abstractmethod
from typing import Dict, Any


# Strategy interface for emission source classes that creates API parameters.
class ParametersStrategy(ABC):
    @abstractmethod
    def makeParameters(self) -> Dict[str, Any]:
        pass
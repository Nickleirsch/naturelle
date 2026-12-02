# Strategy Design Pattern
# Abstract base class that defines the interface for different suggestion generation strategies.
# Allows different algorithms for generating suggestions to be used interchangeably.

from abc import ABC, abstractmethod

class SuggestionEngine(ABC):
    """
    Abstract base class for implementing different suggestion generation strategies.
    
    This class defines the contract that all concrete suggestion engines must follow,
    enabling the Strategy pattern where different algorithms can be plugged in
    without changing the client code.
    """
    
    @abstractmethod
    def generate_suggestion(self, user=None):
        """
        Generate a suggestion for the given user.
        
        Args:
            user: The user for whom to generate suggestions
            
        Returns:
            Suggestion object or None if no suggestion can be generated
        """
        pass

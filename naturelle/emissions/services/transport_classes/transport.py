from abc import ABC

from emissions.services.emission_base import EmissionSource


# Transport class which is a subclass of EmissionSource.
class Transport(EmissionSource, ABC):
    def __init__(self, distance: float):
        self.distance = distance


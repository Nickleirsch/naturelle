from abc import ABC

from emissions.services.emission_base import EmissionSource


# Clothing class which is a subclass of EmissionSource.
class Clothing(EmissionSource, ABC):
    def __init__(self):
        super().__init__()

    def makeParameters(self):
        pass
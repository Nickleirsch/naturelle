from abc import ABC

from emissions.services.emission_base import EmissionSource


# Utility class which is a subclass of EmissionSource.
class Utility(EmissionSource, ABC):
    pass
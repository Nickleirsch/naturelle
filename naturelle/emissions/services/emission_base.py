from abc import ABC

from emissions.services.parameters_strategy import ParametersStrategy

# Base class for emission sources
class EmissionSource(ParametersStrategy, ABC):
    pass
from emissions.services.clothing_classes.pant import Pant
from emissions.services.clothing_classes.shoes import Shoes
from emissions.services.clothing_classes.tshirt import Tshirt
from emissions.services.transport_classes.bus import Bus
from emissions.services.transport_classes.car import Car
from emissions.services.transport_classes.flight import Flight
from emissions.services.utility_classes.electricity import Electricity
from emissions.services.utility_classes.water import Water


# EmissionSourceFactory is a factory class that creates instances of different emission source classes
class EmissionSourceFactory:
    @staticmethod
    def createEmissionSource(type: str, **kwargs):
        if type == "car":
            return Car(**kwargs)
        elif type == "bus":
            return Bus(**kwargs)
        elif type == "flight":
            return Flight(**kwargs)
        elif type == "electricity":
            return Electricity(**kwargs)
        elif type == "water":
            return Water(**kwargs)
        elif type == "tshirt":
            return Tshirt(**kwargs)
        elif type == "pant":
            return Pant(**kwargs)
        elif type == "shoes":
            return Shoes(**kwargs)
        else:
            raise ValueError(f"Unknown emission source type: {type}")
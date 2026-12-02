from typing import Dict, Any

from emissions.services.utility_classes.utility import Utility


# Water class which is a subclass of Utility.
class Water(Utility):
    def __init__(self, volume: float):
        self.volume = volume

    def makeParameters(self) -> Dict[str, Any]:
        return {
            "emission_factor": {
                "activity_id": "water_supply-type_na",
                "source": "BEIS",
                "region": "GB",
                "year": 2016,
                "source_lca_activity": "upstream",
                "data_version": "^22"
            },
            "parameters": {
                "volume": self.volume,
                "volume_unit": "l"
            }
        }
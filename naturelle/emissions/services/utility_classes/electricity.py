from emissions.services.utility_classes.utility import Utility


# Electricity class which is a subclass of Utility.
class Electricity(Utility):
    def __init__(self, kwh: float):
        self.kwh = kwh

    def makeParameters(self):
        return {
            "emission_factor": {
                "activity_id": "electricity-supply_grid-source_supplier_mix",
                "source": "BEIS",
                "region": "AFRICA",
                "year": 2021,
                "source_lca_activity": "well_to_tank",
                "data_version": "^22"
            },
            "parameters": {
                "energy": self.kwh,
                "energy_unit": "kWh"
            }
        }
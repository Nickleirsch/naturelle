from emissions.services.transport_classes.transport import Transport


# Bus class which is a subclass of Transport.
class Bus(Transport):
    def __init__(self, distance: float, passengers: int):
        super().__init__(distance)
        self.passengers = passengers

    def makeParameters(self):
        return {
            "emission_factor": {
                "activity_id": "passenger_vehicle-vehicle_type_bus-fuel_source_diesel-distance_na-engine_size_na",
                "source": "ADEME",
                "region": "FR",
                "year": 2021,
                "source_lca_activity": "fuel_upstream-fuel_combustion",
                "data_version": "^22"
            },
            "parameters": {
                "passengers": self.passengers,
                "distance": self.distance,
                "distance_unit": "km"
            }
        }
from emissions.services.transport_classes.transport import Transport


# Car class which is a subclass of Transport.
class Car(Transport):
    def __init__(self, distance: float, passengers: int):
        super().__init__(distance)
        self.passengers = passengers

    def makeParameters(self):
        return {
            "emission_factor": {
                "activity_id": "passenger_vehicle-vehicle_type_car-fuel_source_bio_petrol-distance_na-engine_size_medium",
                "source": "UBA",
                "region": "DE",
                "year": 2020,
                "source_lca_activity": "fuel_combustion",
                "data_version": "^22"
            },
            "parameters": {
                "passengers": self.passengers,
                "distance": self.distance,
                "distance_unit": "km"
            }
        }
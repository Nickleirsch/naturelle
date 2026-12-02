from django.conf import settings
from geopy.distance import geodesic
from typing import Dict, Any
import os
import json

from emissions.services.transport_classes.transport import Transport


# Flight class which is a subclass of Transport.
class Flight(Transport):
    airports_data = None

    @staticmethod
    def get_coords(iata_code):
        for airport in Flight.airports_data:
            if airport['iata'] == iata_code:
                return (airport['lat'], airport['lon'])
        raise Exception(f"Airport with IATA code '{iata_code}' not found")

    def __init__(self, source_iata: str, destination_iata: str):
        if Flight.airports_data is None:
            airports_path = os.path.join(settings.BASE_DIR, 'emissions/static/data/airports.json')
            with open(airports_path) as f:
                Flight.airports_data = json.load(f)

        origin_coords = Flight.get_coords(source_iata)
        dest_coords = Flight.get_coords(destination_iata)

        distance = geodesic(origin_coords, dest_coords).kilometers
        self.distance = distance
        super().__init__(distance)

    def makeParameters(self) -> Dict[str, Any]:
        return {
            "emission_factor": {
                "activity_id": "passenger_flight-route_type_domestic-aircraft_type_na-distance_na-class_na-rf_excluded-distance_uplift_included",
                "source": "BEIS",
                "region": "GB",
                "year": 2021,
                "source_lca_activity": "fuel_combustion",
                "data_version": "^0"
            },
            "parameters": {
                "passengers": 1,
                "distance": self.distance,
                "distance_unit": "km"
            }
        }

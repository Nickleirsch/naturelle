from emissions.services.clothing_classes.clothing import Clothing


# Tshirt class which is a subclass of Clothing.
class Tshirt(Clothing):
    def __init__(self, weight_grams: float):
        super().__init__()
        self.weight_grams = weight_grams  # e.g., 150g

    def makeParameters(self):
        return {
            "emission_factor": {
                "activity_id": "consumer_goods-type_cotton_t_shirt",  # Can change based on materialType if needed
                "source": "CAEP",
                "region": "CN",
                "year": 2022,
                "source_lca_activity": "cradle_to_gate",
                "data_version": "^22"
            },
            "parameters": {
                "weight": self.weight_grams / 1_000_000,  # Convert grams to metric tons
                "weight_unit": "t"
            }
        }

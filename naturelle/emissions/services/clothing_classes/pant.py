from emissions.services.clothing_classes.clothing import Clothing


# Pant class which is a subclass of Clothing.
class Pant(Clothing):
    def __init__(self, quantity: int):
        super().__init__()
        self.quantity = quantity

    def makeParameters(self):
        return {
            "emission_factor": {
                "activity_id": "consumer_goods-type_modal_pants",
                "source": "CAEP",
                "region": "CN",
                "year": 2022,
                "source_lca_activity": "cradle_to_gate",
                "data_version": "^22"
            },
            "parameters": {
                "number": self.quantity
            }
        }
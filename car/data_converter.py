import json
from langchain_core.documents import Document


class DataConverter:
    def __init__(self, file_path: str):
        self.file_path = file_path

    def convert(self):
        docs = []

        # Load VIN JSON file
        with open(self.file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # vPIC always returns results as a list
        results = data.get("Results", [])

        for r in results:
            vin = r.get("VIN", "UNKNOWN")

            content = (
                f"Type: VIN Vehicle Data\n"
                f"VIN: {vin}\n"
                f"Make: {r.get('Make', 'N/A')}\n"
                f"Model: {r.get('Model', 'N/A')}\n"
                f"Model Year: {r.get('ModelYear', 'N/A')}\n"
                f"Trim: {r.get('Trim', 'N/A')}\n"
                f"Vehicle Type: {r.get('VehicleType', 'N/A')}\n"
                f"Body Class: {r.get('BodyClass', 'N/A')}\n"
                f"Doors: {r.get('Doors', 'N/A')}\n"
                f"Engine Cylinders: {r.get('EngineCylinders', 'N/A')}\n"
                f"Engine HP: {r.get('EngineHP', 'N/A')}\n"
                f"Engine Displacement (L): {r.get('DisplacementL', 'N/A')}\n"
                f"Fuel Type: {r.get('FuelTypePrimary', 'N/A')}\n"
                f"Transmission: {r.get('TransmissionStyle', 'N/A')}\n"
                f"Transmission Speeds: {r.get('TransmissionSpeeds', 'N/A')}\n"
                f"Drive Type: {r.get('DriveType', 'N/A')}\n"
                f"Manufacturer: {r.get('Manufacturer', 'N/A')}\n"
                f"Plant Country: {r.get('PlantCountry', 'N/A')}\n"
                f"Plant State: {r.get('PlantState', 'N/A')}\n"
                f"Plant City: {r.get('PlantCity', 'N/A')}\n"
                f"Airbags Front: {r.get('AirBagLocFront', 'N/A')}\n"
                f"Airbags Side: {r.get('AirBagLocSide', 'N/A')}\n"
                f"Airbags Curtain: {r.get('AirBagLocCurtain', 'N/A')}\n"
                f"GVWR: {r.get('GVWR', 'N/A')}\n"
                f"VIN Decode Status: {r.get('ErrorText', 'N/A')}"
            )

            docs.append(
                Document(
                    page_content=content,
                    metadata={
                        "type": "vin",
                        "vin": vin,
                        "make": r.get("Make"),
                        "model": r.get("Model"),
                        "year": r.get("ModelYear"),
                        "fuel_type": r.get("FuelTypePrimary"),
                        "engine_cylinders": r.get("EngineCylinders"),
                        "body_class": r.get("BodyClass"),
                        "vehicle_type": r.get("VehicleType"),
                    },
                )
            )

        return docs

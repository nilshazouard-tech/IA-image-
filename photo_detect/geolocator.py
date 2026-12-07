class Geolocator:
    def __init__(self):
        from geoclip import GeoCLIP

        self.model = GeoCLIP()

    def predict(self, image_path, top_k=5):
        results = self.model.predict(image_path, top_k=top_k)
        return [
            {"latitude": lat, "longitude": lon, "confidence": score}
            for lat, lon, score in results
        ]

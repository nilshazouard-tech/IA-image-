class Geolocator:
    def __init__(self):
        from geoclip import GeoCLIP

        self.model = GeoCLIP()

    def predict(self, image_path, top_k=5):
        result = self.model.predict(image_path, top_k=top_k)

        if isinstance(result, tuple) and len(result) == 2:
            gps_batch, scores = result
            return [
                {
                    "latitude": float(gps[0]),
                    "longitude": float(gps[1]),
                    "confidence": float(score),
                }
                for gps, score in zip(gps_batch, scores)
            ]

        return [
            {"latitude": float(lat), "longitude": float(lon), "confidence": float(score)}
            for lat, lon, score in result
        ]

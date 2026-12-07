import argparse
import json

from photo_detect.exif_reader import read_exif
from photo_detect.geocode import reverse_geocode, build_map


def analyze_photo(image_path, use_ai=True):
    report = {"fichier": image_path}

    exif = read_exif(image_path)
    if exif:
        report["date"] = exif["date"]
        report["appareil"] = exif["camera"]
        report["reglages"] = exif["settings"]

        if exif["gps"]:
            lat, lon = exif["gps"]
            report["lieu_exif"] = {
                "latitude": lat,
                "longitude": lon,
                "adresse": reverse_geocode(lat, lon),
                "confiance": "elevee (metadonnees exactes)",
            }
            build_map(lat, lon, label=image_path)
            report["carte"] = "map.html"

    if use_ai and "lieu_exif" not in report:
        from photo_detect.geolocator import Geolocator

        geolocator = Geolocator()
        predictions = geolocator.predict(image_path, top_k=5)
        report["lieu_ia"] = predictions
        report["date"] = report.get("date") or "inconnue (photo sans metadonnees)"

        from photo_detect.content_analyzer import ContentAnalyzer

        analyzer = ContentAnalyzer()
        report["contenu"] = analyzer.analyze(image_path)

    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Analyse une photo : quand et ou")
    parser.add_argument("image", help="chemin de la photo")
    parser.add_argument("--no-ai", action="store_true", help="EXIF seulement (rapide)")
    args = parser.parse_args()

    result = analyze_photo(args.image, use_ai=not args.no_ai)
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))

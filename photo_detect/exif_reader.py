from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS


def _convert_to_degrees(value):
    degrees, minutes, seconds = [float(v) for v in value]
    return degrees + minutes / 60 + seconds / 3600


def _get_gps(exif_data):
    gps_info = exif_data.get("GPSInfo")
    if not gps_info:
        return None

    gps = {GPSTAGS.get(k, k): v for k, v in gps_info.items()}

    lat_ref = gps.get("GPSLatitudeRef", "N")
    lon_ref = gps.get("GPSLongitudeRef", "E")
    lat = gps.get("GPSLatitude")
    lon = gps.get("GPSLongitude")

    if not lat or not lon:
        return None

    latitude = _convert_to_degrees(lat)
    longitude = _convert_to_degrees(lon)
    if lat_ref != "N":
        latitude = -latitude
    if lon_ref != "W":
        longitude = -longitude

    return latitude, longitude


def read_exif(image_path):
    image = Image.open(image_path)
    raw_exif = image.getexif()
    if not raw_exif:
        return None

    exif = {TAGS.get(k, k): v for k, v in raw_exif.items()}

    result = {
        "date": exif.get("DateTimeOriginal") or exif.get("DateTime"),
        "camera": f"{exif.get('Make', '')} {exif.get('Model', '')}".strip() or None,
        "settings": {
            "iso": exif.get("ISOSpeedRatings"),
            "f_number": exif.get("FNumber"),
            "exposure": exif.get("ExposureTime"),
            "focal_length": exif.get("FocalLength"),
        },
        "gps": _get_gps(exif),
    }
    return result

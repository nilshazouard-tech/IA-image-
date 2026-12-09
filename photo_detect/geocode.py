import requests

NOMINATIM_URL = "https://nominatim.openstreetmap.org/reverse"
HEADERS = {"User-Agent": "photo-detect-ia/1.0 (educational project)"}


def reverse_geocode(latitude, longitude):
    response = requests.get(
        NOMINATIM_URL,
        params={
            "lat": latitude,
            "lon": longitude,
            "format": "json",
            "accept-language": "fr",
        },
        headers=HEADERS,
        timeout=15,
    )
    response.raise_for_status()
    data = response.json()

    address = data.get("address", {})
    parts = [
        address.get("road"),
        address.get("city") or address.get("town") or address.get("village"),
        address.get("state"),
        address.get("country"),
    ]
    return {
        "display_name": data.get("display_name"),
        "summary": ", ".join(p for p in parts if p),
    }


def build_map(latitude, longitude, label="Photo", output="map.html"):
    import folium

    location_map = folium.Map(
        location=[latitude, longitude],
        zoom_start=14,
        tiles="Esri WorldStreetMap",
        attr="Tiles © Esri",
    )
    folium.Marker(
        [latitude, longitude],
        popup=label,
        tooltip="Position estimee",
    ).add_to(location_map)
    location_map.save(output)
    return output

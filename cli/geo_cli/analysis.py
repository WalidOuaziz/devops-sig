import math
from typing import Optional


def haversine(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    return R * 2 * math.asin(math.sqrt(a))


def bbox_around(lat: float, lon: float, radius_km: float):
    deg = radius_km / 111.32
    lat_min = lat - deg
    lat_max = lat + deg
    lon_min = lon - deg / abs(math.cos(math.radians(lat)) + 0.0001)
    lon_max = lon + deg / abs(math.cos(math.radians(lat)) + 0.0001)
    return {
        "lat_min": lat_min,
        "lat_max": lat_max,
        "lon_min": lon_min,
        "lon_max": lon_max,
    }


def classify_point(lat: float, lon: float) -> str:
    if -90 <= lat <= 90 and -180 <= lon <= 180:
        if abs(lat) < 23.5:
            return "Zone tropicale"
        elif abs(lat) < 66.5:
            return "Zone tempérée"
        else:
            return "Zone polaire"
    return "Coordonnées invalides"

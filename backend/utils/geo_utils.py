"""Geographic calculation utilities."""

import math


def haversine_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calculate the Haversine distance between two points in meters."""
    R = 6371000  # Earth radius in meters

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lng2 - lng1)

    a = math.sin(delta_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def format_distance(meters: float) -> str:
    """Format distance to human-readable string."""
    if meters < 1000:
        return f"{meters:.0f} 米"
    return f"{meters / 1000:.1f} 公里"


def estimate_travel_duration(meters: float, mode: str = "driving") -> float:
    """Estimate travel duration in minutes."""
    if mode == "walking":
        # Average walking speed: 5 km/h = ~83 m/min
        return meters / 83
    elif mode == "transit":
        # Assume average 30 km/h including stops
        return meters / 500
    else:
        # Driving: assume average 40 km/h in city
        return meters / 667


def is_within_radius(lat1: float, lng1: float, lat2: float, lng2: float, radius_m: float) -> bool:
    """Check if two points are within a given radius."""
    return haversine_distance(lat1, lng1, lat2, lng2) <= radius_m

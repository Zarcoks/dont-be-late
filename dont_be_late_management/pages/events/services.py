from geopy.exc import GeocoderServiceError, GeocoderTimedOut
from geopy.geocoders import Nominatim

geolocator = Nominatim(user_agent="dont_be_late_app", timeout=5)


# This will gather the latitude / longitude from Nominatim API
def geocode_address(address: str, postal: str, city: str):
    query = f"{address}, {postal} {city}".strip(", ")
    try:
        location = geolocator.geocode(query)
    except (GeocoderTimedOut, GeocoderServiceError):
        return None

    if not location:
        return None

    return float(location.latitude), float(location.longitude)
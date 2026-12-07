import requests
import os
from django.conf import settings

DISRUPTIONS_PATH = "/disruptions_bulk/disruptions/v2" 
TIMEOUT_SECONDS = 30

class IdfmError(Exception):
    pass
    
#API which converts idfm response to JSON
def fetch_disruptions():
    
    api_key = os.getenv("IDFM_API_KEY")
    base_url =    base_url = (os.getenv("IDFM_DISRUPTIONS_BASE_URL") or os.getenv("IDFM_BASE_URL") or "").rstrip("/")
    url = base_url + DISRUPTIONS_PATH
    
    response = requests.get(
        url,
        headers={"apikey": api_key, "Accept": "application/json"},
        timeout=TIMEOUT_SECONDS,
    )

    if response.status_code != 200:
        raise IdfmError(f"API IDFM : HTTP {response.status_code} {response.text[:200]}")

    data = response.json()

    return data
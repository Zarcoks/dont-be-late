# use Open-Meteo API and transphorme the anwers to the rules format

import requests

URL_API = "https://api.open-meteo.com/v1/meteofrance"

department_coordinates = {
    "75": (48.86, 2.35),   # Paris
    "77": (48.54, 2.66),   # Melun
    "78": (48.80, 2.13),   # Versailles
    "91": (48.63, 2.44),   # Évry
    "92": (48.89, 2.21),   # Nanterre
    "93": (48.91, 2.44),   # Bobigny
    "94": (48.79, 2.46),   # Créteil
    "95": (49.04, 2.06),   # Cergy
}


# hour-by-hour forecasts for 2 days (nothing if erreur)
def fetch_forecast(postal_code):
    department = postal_code[:2]
    if department in department_coordinates:
        position = department_coordinates[department]
    else:
        position = department_coordinates["75"]

    latitude, longitude = position

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,snowfall,wind_gusts_10m,weather_code",
        "timezone": "Europe/Paris",
        "forecast_days": 2,
    }

    try:
        response = requests.get(URL_API, params=params, timeout=10)
    except Exception:
        return None

    if response.status_code == 200:
        return response.json()

    return None

# weather during this hour
def extract_weather(forecast, hour):
    hourly = forecast["hourly"]
    hour_text = hour.strftime("%Y-%m-%dT%H:00")      # format "2026-12-08T09:00"

    # position in the list of hour
    index = hourly["time"].index(hour_text)          
    temperature = hourly["temperature_2m"][index]
    humidity = hourly["relative_humidity_2m"][index]
    rain = hourly["precipitation"][index]
    wind_gusts = hourly["wind_gusts_10m"][index]

    snow = False
    if hourly["snowfall"][index] > 0 :
        snow = True
    fog = False
    if hourly["weather_code"][index] == 45 or hourly["weather_code"][index] == 48 :
        fog = True
    thunderstorm = False
    if hourly["weather_code"][index] == 95 or hourly["weather_code"][index] == 96 or hourly["weather_code"][index] == 99 :
        thunderstorm = True
    drought = False
    low_sun = False
    heatwave = False
    if temperature > 35 :
        heatwave = True
    autumn = False
    if 11 >= hour.month >= 9 :
        autumn = True

    weather = {
        "temperature" : temperature,
        "humidity" : humidity,
        "rain" : rain,
        "wind_gusts" : wind_gusts,
        "snow" : snow,
        "fog" : fog,
        "thunderstorm" : thunderstorm,
        "drought" : drought,
        "low_sun" : low_sun,
        "heatwave" : heatwave,
        "autumn" : autumn,
        "month" : hour.month,
    }

    return weather


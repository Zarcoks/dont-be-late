# use Open-Meteo API and transphorme the anwers to the rules format

import requests

URL_API = "https://api.open-meteo.com/v1/meteofrance"

DEPARTMENT_COORDINATES = {
    "75": (48.86, 2.35),   # Paris
    "77": (48.54, 2.66),   # Melun
    "78": (48.80, 2.13),   # Versailles
    "91": (48.63, 2.44),   # Évry
    "92": (48.89, 2.21),   # Nanterre
    "93": (48.91, 2.44),   # Bobigny
    "94": (48.79, 2.46),   # Créteil
    "95": (49.04, 2.06),   # Cergy
}

#Return the label of the weather - only weather that can make cause disruptions
def get_weather_label(weather_code, temperature=0):
    if weather_code in (45, 48):
        return "Fog"
    if weather_code in (65, 82):
        return "Heavy rain"
    if weather_code in (71, 73, 75, 77, 85, 86):
        return "Snow"
    if weather_code in (95, 96, 99):
        return "Storm"
    if temperature > 35:
        return "Heatwave"
    return "Normal"

# REturn JSON API data 
def fetch_forecast(department, target_day):
    position = DEPARTMENT_COORDINATES.get(department)
    if position is None:
        return None

    latitude, longitude = position
    day_str = target_day.strftime("%Y-%m-%d")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,snowfall,wind_gusts_10m,weather_code",
        "timezone": "Europe/Paris",
        "start_date": day_str,
        "end_date": day_str,
    }

    try:
        response = requests.get(URL_API, params=params, timeout=10)
    except Exception:
        return None

    if response.status_code == 200:
        return response.json()

    return None

#Return a tab of weather data for every hour of the day
def parse_day_forecasts(raw_data):
    hourly = raw_data["hourly"]
    forecasts = []

    for hour in range(len(hourly["time"])):
        temperature = hourly["temperature_2m"][hour]
        weather_code = hourly["weather_code"][hour]

        forecasts.append({
            "hour": hour,
            "weather_code": weather_code,
            "label": get_weather_label(weather_code, temperature),
            "temperature": temperature,
            "humidity": hourly["relative_humidity_2m"][hour],
            "precipitation": hourly["precipitation"][hour],
            "snowfall": hourly["snowfall"][hour],
            "wind_gusts": hourly["wind_gusts_10m"][hour],
        })

    return forecasts



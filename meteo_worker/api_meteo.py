#Api meteo aprés la similation parce que je suis une stress qui ces pas mal concentre sur la similation par peur que ça ne fonctionne pas

import requests

URL_API = "https://api.open-meteo.com/v1/meteofrance"

# Coordinates (latitude, longitude) de l'Île-de-France
COORDONNEES = {
    "75": (48.86, 2.35),   # Paris
    "77": (48.54, 2.66),   # Melun
    "78": (48.80, 2.13),   # Versailles
    "91": (48.63, 2.44),   # Évry
    "92": (48.89, 2.21),   # Nanterre
    "93": (48.91, 2.44),   # Bobigny
    "94": (48.79, 2.46),   # Créteil
    "95": (49.04, 2.06),   # Cergy
}


def telecharger_prevision(code_postal):
    departement = code_postal[:2]    # 91000 -> 91

    # Coordinates of the department (Paris if the department is unknown)
    if departement in COORDONNEES:
        latitude, longitude = COORDONNEES[departement]
    else:
        latitude, longitude = COORDONNEES["75"]

    parametres = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,snowfall,wind_gusts_10m,weather_code",
        "timezone": "Europe/Paris",
        "forecast_days": 2,      # today and tomorrow
    }

    # Send the request (if there is no Internet, we return None)
    try:
        reponse = requests.get(URL_API, params=parametres, timeout=10)
    except Exception:
        return None

    # 200 means "OK"; anything else is an error
    if reponse.status_code != 200:
        return None

    return reponse.json()


def extraire_meteo(donnees, heure):
    heures = donnees["hourly"]

    # Find the position of the class hour in the list, e.g. "2026-11-28T09:00"
    texte_heure = heure.strftime("%Y-%m-%dT%H:00")
    i = heures["time"].index(texte_heure)

    temperature = heures["temperature_2m"][i]
    humidite = heures["relative_humidity_2m"][i]
    pluie = heures["precipitation"][i]        # mm/h
    neige = heures["snowfall"][i]
    rafales = heures["wind_gusts_10m"][i]     # km/h
    code = heures["weather_code"][i]          # weather code: 45/48 = fog, 95/96/99 = storm

    meteo = {
        "temperature": temperature,
        "humidite": humidite,
        "pluie": pluie,
        "rafales": rafales,
        "neige": neige > 0,
        "brouillard": code == 45 or code == 48,
        "orage": code == 95 or code == 96 or code == 99,
        "secheresse": False,     # not computed in this version
        "soleil_bas": False,     # not computed in this version
        "canicule": temperature > 35,
        "automne": heure.month >= 9 and heure.month <= 11,
        "mois": heure.month,
    }
    return meteo
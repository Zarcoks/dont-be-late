# Simulation meteo
# Même code postal + même mois -> toujours la même météo, parce que flemme de varie plus

import random

# Température moyenne en Île-de-France pour chaque mois (janvier = 1)
TEMPERATURE_MOYENNE = {
    1: 4, 2: 5, 3: 9, 4: 12, 5: 16, 6: 20,
    7: 24, 8: 24, 9: 19, 10: 14, 11: 8, 12: 5,
}


def simuler_meteo(code_postal, mois):
    # Le "hasard" dépend du code postal et du mois : on obtient toujours le même résultat
    hasard = random.Random(code_postal + "-" + str(mois))

    temperature = round(hasard.gauss(TEMPERATURE_MOYENNE[mois], 6), 1)
    pluie = round(max(0.0, hasard.gauss(1, 4)), 1)   # en mm/h, jamais négatif

    meteo = {
        "temperature": temperature,
        "humidite": hasard.randint(30, 100),           # en %
        "pluie": pluie,
        "rafales": hasard.randint(5, 110),             # en km/h
        "neige": temperature < 2 and hasard.random() < 0.3,
        "brouillard": hasard.random() < 0.1,
        "orage": hasard.random() < 0.08,
        "secheresse": hasard.random() < 0.2,
        "soleil_bas": hasard.random() < 0.3,
        "canicule": temperature > 35,
        "automne": mois >= 9 and mois <= 11,
        "mois": mois,
    }
    return meteo
# Les règles : quelle météo provoque combien de minutes de retard.


def retard_attendu(retard_min, retard_max, probabilite):
    # On prend le milieu entre le retard min et max, multiplié par la probabilité
    return (retard_min + retard_max) / 2 * probabilite


def regles_declenchees(m):
    """Renvoie la liste des règles déclenchées par la météo m.
    Chaque règle est un tuple (nom, minutes de retard)."""
    regles = []

    # Chaleur
    if m["temperature"] > 30:
        regles.append(("Chaleur > 30 °C", retard_attendu(3, 5, 1.0)))
    if m["canicule"]:
        regles.append(("Canicule", retard_attendu(8, 15, 0.3)))
    if m["temperature"] > 30 and m["secheresse"]:
        regles.append(("Chaleur et sécheresse", retard_attendu(10, 30, 0.05)))

    # Froid
    if m["temperature"] < 0:
        regles.append(("Gel", retard_attendu(5, 10, 1.0)))
    if m["temperature"] < 0 and m["humidite"] > 80:
        regles.append(("Gel et humidité", retard_attendu(8, 12, 1.0)))
    if m["neige"]:
        regles.append(("Neige", retard_attendu(15, 30, 1.0)))

    # Pluie (en mm/h)
    if m["pluie"] > 0 and m["pluie"] <= 2.5:
        regles.append(("Pluie faible", retard_attendu(2, 2, 1.0)))
    if m["pluie"] > 2.5 and m["pluie"] <= 10:
        regles.append(("Pluie forte", retard_attendu(6, 8, 1.0)))
    if m["pluie"] > 10:
        regles.append(("Pluie très forte", retard_attendu(20, 40, 1.0)))

    # Vent (rafales en km/h)
    if m["rafales"] > 60 and m["rafales"] <= 90:
        regles.append(("Rafales 60-90 km/h", retard_attendu(5, 5, 1.0)))
    if m["rafales"] > 90:
        regles.append(("Rafales > 90 km/h", retard_attendu(20, 40, 1.0)))

    # Autres
    if m["brouillard"]:
        regles.append(("Brouillard", retard_attendu(6, 6, 1.0)))
    if m["orage"]:
        regles.append(("Orage", retard_attendu(10, 10, 1.0)))
    if m["automne"] and m["pluie"] > 0:
        regles.append(("Automne et pluie", retard_attendu(4, 4, 1.0)))
    if m["soleil_bas"]:
        regles.append(("Soleil bas", retard_attendu(1, 2, 1.0)))

    return regles
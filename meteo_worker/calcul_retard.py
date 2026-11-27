# calcul_retard.py
# Calcule le retard dû à la météo : on garde la règle qui donne le plus de retard
# (comme demandé dans le cahier des charges).

from meteo_worker.regles_meteo import regles_declenchees


def calculer_retard(meteo):
    """Renvoie (retard en minutes, nom de la cause)."""
    regles = regles_declenchees(meteo)

    # Aucune règle déclenchée : pas de retard
    if len(regles) == 0:
        return 0, ""

    # On cherche la règle qui donne le plus de retard
    pire = regles[0]
    for regle in regles:
        if regle[1] > pire[1]:
            pire = regle

    nom = pire[0]
    minutes = pire[1]
    return minutes, nom
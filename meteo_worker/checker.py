# Chaque soir, on regarde la météo des cours de demain (car le niveau d'anglais que j'ai est exelent et je vais definitivement me rapeler de la signification de checker merci adam)
# et on enregistre le retard prévu dans GuessLog.

from datetime import date, timedelta

from django.utils import timezone

from dont_be_late_management.models import CalendarEvent, GuessLog, Meteo
from meteo_worker.api_meteo import telecharger_prevision, extraire_meteo
from meteo_worker.simulation import simuler_meteo
from meteo_worker.calcul_retard import calculer_retard


def trouver_prevision(code_postal, jour):
    """Renvoie la prévision de l'API pour un code postal.
    On regarde d'abord si elle est déjà dans la base (le cache).
    Renvoie None si l'API ne répond pas."""
    departement = code_postal[:2]    # 91000 -> 91

    # 1. Déjà une prévision pour ce code postal ce jour-là ?
    prevision = Meteo.objects.filter(day=jour, postal=code_postal).first()
    if prevision is not None:
        return prevision.data

    # 2. Sinon, déjà une prévision pour ce département ?
    prevision = Meteo.objects.filter(day=jour, department=departement).first()
    if prevision is not None:
        return prevision.data

    # 3. Sinon, on demande à l'API
    data = telecharger_prevision(code_postal)
    if data is None:
        return None

    # On enregistre la réponse pour la prochaine fois
    Meteo.objects.create(postal=code_postal, department=departement, day=jour, data=data)
    return data


def verifier_demain():
    """Fonction principale : vérifie tous les cours de demain."""
    aujourd_hui = date.today()
    demain = aujourd_hui + timedelta(days=1)

    # On supprime les vieilles prévisions pour que la table ne grossisse pas
    Meteo.objects.filter(day__lt=aujourd_hui).delete()

    # Tous les cours qui commencent demain
    evenements = CalendarEvent.objects.filter(starting_time__date=demain)

    nombre = 0
    for evenement in evenements:
        # Si le cours n'a pas de lieu, on ne peut pas savoir la météo : on passe au suivant
        if evenement.location is None:
            continue

        code_postal = evenement.location.postal.strip()

        # Heure de début du cours, en heure de Paris
        heure = timezone.localtime(evenement.starting_time).replace(tzinfo=None)

        # Vraie météo de l'API, ou météo simulée si l'API ne répond pas
        donnees = trouver_prevision(code_postal, demain)
        if donnees is None:
            print("API météo indisponible, on utilise la météo simulée")
            meteo = simuler_meteo(code_postal, demain.month)
        else:
            meteo = extraire_meteo(donnees, heure)

        # On applique les règles : on garde la cause qui donne le plus de retard
        retard, cause = calculer_retard(meteo)

        raison = ""
        if cause != "":
            raison = "Météo : " + cause

        # On enregistre le retard prévu
        GuessLog.objects.create(
            event=evenement,
            guessed_delay=round(retard),
            reason=raison,
            guess_time=timezone.now(),
        )
        nombre = nombre + 1

    return nombre
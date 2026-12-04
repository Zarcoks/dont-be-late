from celery import shared_task

from .checker import verifier_demain


@shared_task(name="meteo_worker.check_tomorrow")
def tache_meteo():
    return verifier_demain()
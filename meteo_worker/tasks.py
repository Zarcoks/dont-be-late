# lets Celery run check_tomorrow every evening

from celery import shared_task

from meteo_worker.weather_checker import check_tomorrow

@shared_task(name="meteo_worker.check_tomorrow")
def check_tomorrow_task():
    return check_tomorrow()
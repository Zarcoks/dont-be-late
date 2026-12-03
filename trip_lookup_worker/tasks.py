from celery import shared_task
from django.contrib.auth.models import User

from . import idfm_lookup


@shared_task(name='trip_lookup_worker.build_trips')
def build_trips():
    for user in User.objects.all():
        idfm_lookup.build_best_trip_for_tomorrow(user)

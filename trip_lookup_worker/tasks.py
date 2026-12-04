from datetime import timedelta
from celery import shared_task
from django.contrib.auth.models import User
from django.utils import timezone
from . import idfm_lookup


@shared_task(name='trip_lookup_worker.build_trips')
def build_trips():
    target_day = timezone.localdate() + timedelta(days=1)

    for user in User.objects.all():
        idfm_lookup.build_or_update_trip(user, target_day)

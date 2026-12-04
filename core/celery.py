import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

app = Celery('dont_be_late')


app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()
app.autodiscover_tasks(['calendar_worker', 'meteo_worker', 'trip_lookup_worker'])

app.conf.timezone = 'Europe/Paris'
app.conf.beat_schedule_filename = os.environ.get('CELERYBEAT_SCHEDULE', '/tmp/celerybeat-schedule')
app.conf.beat_schedule = {
    'sync_calendars': {
        'task': 'calendar_worker.sync_calendars',
        'schedule': 3600, # in seconds
    },
    'build_trips': {
        'task': 'trip_lookup_worker.build_trips',
        'schedule': crontab(hour=20, minute=0),
    },
    # 'check_tomorrow_weather': {
    #     'task': 'meteo_worker.check_tomorrow',
    #     'schedule': crontab(hour=20, minute=0),
    # }, # TODO waiting to be functionnal
}

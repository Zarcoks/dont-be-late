# to test without waiting for 8 pm:  uv run manage.py meteo

from django.core.management.base import BaseCommand

from meteo_worker.weather_checker import check_tomorrow


class Command(BaseCommand):
    help = "Checks the weather for tomorrow's classes."

    def handle(self, *args, **options):
        checked_count = check_tomorrow()
        print(checked_count, "event(s) checked")
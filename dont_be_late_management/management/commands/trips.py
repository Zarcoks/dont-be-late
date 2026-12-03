from django.core.management.base import BaseCommand

from trip_lookup_worker.tasks import build_trips


class Command(BaseCommand):
    help = "Search on the API for the best journeys of all users"

    def handle(self, *args, **options):
        build_trips()

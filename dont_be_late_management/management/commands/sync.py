from django.core.management.base import BaseCommand
from calendar_worker.synchroniser import *


class Command(BaseCommand):
    help = "Run a sync of specific calendar (given url)."

    def handle(self, *args, **options):
        synchronise_calendars()

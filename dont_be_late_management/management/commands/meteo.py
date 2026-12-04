# Pour tester sans attendre 20h :  uv run manage.py meteo

from django.core.management.base import BaseCommand

from meteo_worker.checker import verifier_demain


class Command(BaseCommand):
    help = "Vérifie la météo pour les cours de demain."

    def handle(self, *args, **options):
        nombre = verifier_demain()
        print(nombre, "événement(s) vérifié(s)")
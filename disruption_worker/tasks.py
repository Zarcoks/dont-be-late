from celery import shared_task
from datetime import timedelta
from django.utils import timezone
from disruption_worker.services.idfm import IdfmError, fetch_disruptions
from disruption_worker.services.disruption import parse_disruptions
from disruption_worker.services.planning import first_events_of_day, matching_disrupt_to_travel, trip_of_event
from disruption_worker.services.delay import estimate_delay_per_event
from dont_be_late_management.models import GuessLog

@shared_task
def worker_for_tomorrow():
    #Get events for tomorrow
    tomorrow = timezone.localdate() + timedelta(days=1)
    events_user = first_events_of_day(tomorrow)
    print(f"{len(events_user)} événement le {tomorrow}")

    #Call Idfm API
    if not events_user : 
        print("Pas d'événements, pas d'appel API")
        return

    data = fetch_disruptions()

    #Transform JSON to Python
    if not data : 
        print("Pas de perturbations")
        return
    
    disruptions = parse_disruptions(data)
    print(f"{len(disruptions)} perturbations récupérées")

    #Search disruption per trip and user estimate_delay_user to get delay_max
    for event in events_user:
        trip = trip_of_event(event)
        if trip is None:
            print(event.calendar.user.username, ": pas de trajet enregistré")
            continue

        #Take the disruption which begin 2 hours ago
        start = event.starting_time - timedelta(hours=2)
        end = event.starting_time
        found = matching_disrupt_to_travel(trip, disruptions, start, end)

        print("-", event.calendar.user.username, event.event_title, ":", len(found), "perturbations")
        for disruption in found:
            print("   ", disruption.severity, disruption.title)

        #Estimate the delay (in minutes) and save it in GuessLog
        delay_max = estimate_delay_per_event(found)
        GuessLog.objects.create(
            event=event,
            guessed_delay=delay_max,
            guess_time=timezone.now(),
        )
        print("retard estimé :", delay_max, "min")
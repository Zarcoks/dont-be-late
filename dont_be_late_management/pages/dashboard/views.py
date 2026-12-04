from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from disruption_worker.services.planning import trip_of_event
from dont_be_late_management.models import GuessLog
from datetime import timedelta
from dont_be_late_management.models import Calendar, CalendarEvent

@login_required
def index(request):
    tomorrow = timezone.localdate() + timedelta(days=1)

    # latest guess for tomorrow
    calendar = Calendar.objects.filter(user=request.user).first()
    event = CalendarEvent.objects.filter(calendar=calendar, starting_time__date=tomorrow).order_by("starting_time").first()
    guess = GuessLog.objects.filter(event=event).order_by("guess_time").last()

    trip = None
    departure_time = None
    
    if guess:
        trip = trip_of_event(event)

    if trip:
        total = trip.duration + guess.guessed_delay
        departure_time = event.starting_time - timedelta(minutes=total)

    return render(request, 'dont_be_late_management/index.html', {
        "guess": guess,
        "trip": trip,
        "departure_time": departure_time,
    })

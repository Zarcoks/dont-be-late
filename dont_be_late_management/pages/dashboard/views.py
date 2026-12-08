from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from dont_be_late_management.models import BestTripChoice
from datetime import timedelta
from dont_be_late_management.models import Calendar, CalendarEvent, GuessLog

@login_required
def index(request):
    tomorrow = timezone.localdate() + timedelta(days=1)

    best_trip = (
        BestTripChoice.objects
        .filter(user=request.user, target_day=tomorrow)
        .select_related("origin_location", "arrival_location")
        .last()
    )

    calendar = Calendar.objects.filter(user=request.user).first()
    event = None
    if calendar:
        event = (
            CalendarEvent.objects
            .filter(calendar=calendar, starting_time__date=tomorrow)
            .order_by("starting_time")
            .first()
        )

    trip_minutes = best_trip.transport_minutes if best_trip else 0
    disruption_minutes = best_trip.disruption_minutes if best_trip else 0
    weather_minutes = 0
    weather_cause = ""

    if event:
        weather_log = GuessLog.objects.filter(event=event).order_by("guess_time").last()
        if weather_log and weather_log.guessed_delay > 0:
            weather_minutes = weather_log.guessed_delay 
            weather_cause = f"Weather: {weather_log.reason}"

    total_delay_minutes = disruption_minutes + weather_minutes
    total_minutes = trip_minutes + disruption_minutes + weather_minutes + 15 # TODO this +15 ("marge") should be edittable in settings

    departure_time = None
    if best_trip and event:
        departure_time = event.starting_time - timedelta(minutes=total_minutes)

    return render(request, "dont_be_late_management/index.html", {
        "best_trip": best_trip,
        "event": event,
        "departure_time": departure_time,
        "tomorrow": tomorrow,
        "trip_minutes": trip_minutes,
        "disruption_minutes": disruption_minutes,
        "weather_minutes": weather_minutes,
        "weather_cause": weather_cause,
        "total_delay_minutes": total_delay_minutes,
        "total_minutes": total_minutes,
    })
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from dont_be_late_management.models import BestTripChoice
from datetime import timedelta
from dont_be_late_management.models import Calendar, CalendarEvent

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

    departure_time = None
    if best_trip and event:
        total_seconds = best_trip.transport_duration + best_trip.disruption_duration
        departure_time = event.starting_time - timedelta(seconds=total_seconds)

    return render(request, "dont_be_late_management/index.html", {
        "best_trip": best_trip,
        "event": event,
        "departure_time": departure_time,
        "tomorrow": tomorrow,
    })
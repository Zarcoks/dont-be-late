import os
from datetime import timedelta
import requests
from django.utils import timezone

from dont_be_late_management.models import BestTripChoice, Location
from disruption_worker.services.idfm import fetch_disruptions
from disruption_worker.services.disruption import parse_disruptions, _parse_datetime_field
from disruption_worker.services.delay import estimate_delay_per_event

def format_advised_trip(journey: dict) -> str:
    # This is used to convert the route and stops into a string recap
    steps = []
    for section in journey.get("sections", []):
        if section.get("type") == "public_transport":
            info = section.get("display_informations", {})
            line_name = info.get("code") or info.get("label") or "Public transport"
            from_name = section.get("from", {}).get("name", "Unknown stop")
            to_name = section.get("to", {}).get("name", "Unknown stop")
            steps.append(f"{line_name} ({from_name} -> {to_name})")

    return " | ".join(steps) if steps else "Walking trip"


def get_disruptions_info(journey: dict, api_key: str, navitia_base_url: str):
    data = fetch_disruptions()
    disruptions = parse_disruptions(data)

    total_delay = 0
    titles = []

    for section in journey.get("sections", []) :
        
        #because we don't calculate for walking type
        if section.get("type") != "public_transport":
            continue

        line_id = None

        for link in section.get("links", []):
            if link.get("type") == "line":
                line_id = link.get("id")

        if line_id is None:
            continue

        start = _parse_datetime_field(section["departure_date_time"])
        end = _parse_datetime_field(section["arrival_date_time"])
        
        disruptions_of_section = []
        for disruption in disruptions:
            if line_id in disruption.line_ids:
                if disruption.is_active_during_user_trip(start, end):
                    disruptions_of_section.append(disruption)

                    if disruption.title not in titles:
                        titles.append(disruption.title)
        
        delay = estimate_delay_per_event(disruptions_of_section)
        total_delay = total_delay + delay

    cause = " | ".join(titles)

    return total_delay, cause


def get_best_trip_for_day(user, day):
    calendar = getattr(user, "calendar", None)
    if not calendar:
        return None

    first_event = calendar.get_first_event_of(day)

    if not first_event:
        return None

    event_start = getattr(first_event, "starting_time", None)
    if not event_start:
        return None

    arrival_location = getattr(first_event, "location", None)
    if not arrival_location:
        return None

    origin_location = Location.objects.filter(user=user, is_deleted=False, is_default=True).first()
    if not origin_location:
        return None

    from_coords = f"{origin_location.longitude};{origin_location.lattitude}"
    to_coords = f"{arrival_location.longitude};{arrival_location.lattitude}"

    local_start = timezone.localtime(event_start)
    datetime_str = local_start.strftime("%Y%m%dT%H%M%S")

    base_url = (os.getenv("IDFM_BASE_URL") or "").rstrip("/")
    api_key = os.getenv("IDFM_API_KEY")

    if not base_url or not api_key:
        return None

    navitia_base_url = f"{base_url}/v2/navitia"
    journeys_url = f"{navitia_base_url}/journeys"

    params = {
        "from": from_coords,
        "to": to_coords,
        "datetime": datetime_str,
        "datetime_represents": "arrival",
    }
    headers = {
        "apikey": api_key,
    }

    response = requests.get(journeys_url, params=params, headers=headers, timeout=15)
    response.raise_for_status()
    data = response.json()

    journeys = data.get("journeys", [])
    if not journeys:
        return None

    best_journey = journeys[0]

    durations = best_journey.get("durations", {})
    total_duration = best_journey.get("duration") or durations.get("total", 0)
    disruption_duration, disruption_cause = 0, ""
    # disruption_duration, disruption_cause = get_disruptions_info(
    #     journey=best_journey,
    #     api_key=api_key,
    #     navitia_base_url=navitia_base_url,
    # ) # TODO waiting to be functional

    best_trip = BestTripChoice(
        user=user,
        target_day=day,
        transport_duration=int(total_duration),
        disruption_duration=int(disruption_duration),
        disruption_cause=disruption_cause,
        advised_trip=format_advised_trip(best_journey),
        origin_location=origin_location,
        arrival_location=arrival_location,
    )

    return best_trip


def build_or_update_trip(user, day):
    best_trip = get_best_trip_for_day(user, day)
    if not best_trip:
        return

    BestTripChoice.objects.update_or_create(
        user=user,
        target_day=day,
        defaults={
            "transport_duration": best_trip.transport_duration,
            "disruption_duration": best_trip.disruption_duration,
            "disruption_cause": best_trip.disruption_cause,
            "advised_trip": best_trip.advised_trip,
            "origin_location": best_trip.origin_location,
            "arrival_location": best_trip.arrival_location,
        },
    )
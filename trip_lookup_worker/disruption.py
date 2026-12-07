from dataclasses import dataclass, field
from zoneinfo import ZoneInfo
from datetime import datetime
import requests
import os


DISRUPTIONS_PATH = "/disruptions_bulk/disruptions/v2" 
TIMEOUT_SECONDS = 30
PARIS = ZoneInfo("Europe/Paris")
DELAY_BY_SEVERITY = {"BLOQUANTE": 60, "PERTURBEE" : 30}
EARLIEST_EVENT_HOUR = 7

@dataclass
class Disruption :
    id : str
    title : str
    cause : str
    severity : str
    message : str
    periods : list[dict[str, datetime]] = field(default_factory=list)
    line_ids : set[str] = field(default_factory=set)

    #TODO : More useful for the fonctionnality that takes in account the cause "TRAVAUX"
    stop_names : set[str] = field(default_factory=set)

    #Tell if the disruption is on the trip of the user
    def is_active_during_user_trip(self, start, end):
        for period in self.periods:
            period_begin = period["begin"]
            period_end = period["end"]

            starts_before_trip_ends = period_begin < end
            ends_after_trip_starts = period_end > start

            if starts_before_trip_ends and ends_after_trip_starts:
                return True

        return False

#Transform date in format %Y%m%dT%H%M%S to datetime type
def _parse_datetime_field(date) :
    return datetime.strptime(date, "%Y%m%dT%H%M%S").replace(tzinfo=PARIS)

#Transform JSON to Python objects
def parse_disruptions(data) : 
    #Example of data to understand the next move:
    """ 
    data["disruptions"]: [
        id : 
        title : 
        cause :
        severity : 			
        message	:
        shortMessage :
        applicationPeriods	: 
        [
            {
                "begin": 
                "end": 
            },
            ...
        ]
    data["lines"] : [
        id : 
        impactedObjects : 
            [
                {
                    type : 
                    name : 
                    disruptionIds :
                },
                ...
        ]
    lastUpdate : 
    """
    disruptions = {}

    for json_disrupt in data["disruptions"] : 
        disruptions[json_disrupt["id"]] = Disruption(
            id=json_disrupt["id"],
            title=json_disrupt["title"],
            cause=json_disrupt["cause"],
            severity=json_disrupt["severity"],
            message=json_disrupt["message"],
            periods=[
                    {
                        "begin" : _parse_datetime_field(period["begin"]), 
                        "end" : _parse_datetime_field(period["end"])
                    } for period in json_disrupt["applicationPeriods"] 
            ]
        )
        
    for line in data["lines"]:

        for impacted in line["impactedObjects"]:
        
            for disruption_id in impacted["disruptionIds"]:

                python_disruption = disruptions.get(disruption_id)
                python_disruption.line_ids.add(line["id"])
    
                if impacted["type"] == "stop_point":
                     python_disruption.stop_names.add(impacted["name"])

    return list(disruptions.values())

class IdfmError(Exception):
    pass
    
#API which converts idfm response to JSON
def fetch_disruptions():
    
    api_key = os.getenv("IDFM_API_KEY")
    base_url =    base_url = (os.getenv("IDFM_DISRUPTIONS_BASE_URL") or os.getenv("IDFM_BASE_URL") or "").rstrip("/")
    url = base_url + DISRUPTIONS_PATH
    
    response = requests.get(
        url,
        headers={"apikey": api_key, "Accept": "application/json"},
        timeout=TIMEOUT_SECONDS,
    )

    if response.status_code != 200:
        raise IdfmError(f"API IDFM : HTTP {response.status_code} {response.text[:200]}")

    data = response.json()

    return data

#Estimate the delay_max per event. 
#The param "disruptions" needs to be filter per event already
def estimate_delay_per_event(disruptions):
    delay_max = 0
    for disrupt in disruptions : 
        delay = DELAY_BY_SEVERITY.get(disrupt.severity, 0)

        if delay > delay_max : 
            delay_max = delay

    return delay_max

def get_disruptions_info(journey: dict):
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

    return total_delay * 60, cause

#Allows to get the event and match with the disrpution after
def first_events_of_day(day):
    start_of_search = datetime(day.year, day.month, day.day, EARLIEST_EVENT_HOUR, 0, tzinfo=PARIS)
    next_day = day + timedelta(days=1)
    end_of_search = datetime(next_day.year, next_day.month, next_day.day, 0, 0, tzinfo=PARIS)

    #Get the events from the calendar
    events_of_the_day = CalendarEvent.objects.filter(
        starting_time__gte=start_of_search,
        starting_time__lt=end_of_search,
    ).order_by("starting_time")

    first_events = []
    calendars_already_seen = []

    for event in events_of_the_day:
        if event.calendar_id not in calendars_already_seen:
            first_events.append(event)
            calendars_already_seen.append(event.calendar_id)

    return first_events
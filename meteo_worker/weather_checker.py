# for each event tomorrow, weather -> compute the delay

from datetime import date, timedelta

from django.utils import timezone

from dont_be_late_management.models import CalendarEvent, GuessLog, Meteo
from meteo_worker.weather_api import fetch_forecast, extract_weather
from meteo_worker.weather_simulator import simulate_weather
from meteo_worker.delay_calculator import compute_delay


def check_tomorrow():
    today = date.today()
    tomorrow = today + timedelta(days=1)
    all_forecasts = Meteo.objects.all()
    checked_count = 0
    # if past day then delay
    for forecast in all_forecasts:
        if forecast.day < today:
            forecast.delete()
    # if an event happend tomorow we keep it
    events = []
    for event in CalendarEvent.objects.all():
        if event.starting_time.date() == tomorrow:
            events.append(event)
    for event in events:
        if event.location == None:
            continue
        postal_code = event.location.postal
        #start time of the event
        start_hour = timezone.localtime(event.starting_time)
        forecast = find_forecast(postal_code, tomorrow)
        # if api down the similation back up
        if forecast == None :
            print("Weather API unavailable, using simulated weather")
            weather = simulate_weather(postal_code,tomorrow.month)
        else:
            weather = extract_weather(forecast, start_hour)

        delay, cause = compute_delay(weather)
        if cause == "" :
            reason = ""
        else :
            reason = "Weather: " + cause
        GuessLog.objects.create(
            event=event,
            guessed_delay=round(delay),
            reason=reason,
            guess_time=timezone.now(),
        )
        checked_count +=1

    return checked_count
       

def find_forecast(postal_code, day):
    department = postal_code[:2]
    forecast = None
    # did we already do the job for the city ?
    for line in Meteo.objects.all():
        if line.day == day and line.postal == postal_code:
            forecast = line
            break
    if forecast != None:
        return forecast.data

    # did we already do the job for the departement ?
    for line in Meteo.objects.all():
            if line.day == day and line.department == department:
                forecast = line
                break
    if forecast != None:
            return forecast.data

    # sinon api
    forecast = fetch_forecast(postal_code)
    if forecast == None:
        return None

    Meteo.objects.create(postal=postal_code, department=department, day=day, data=forecast)
    return forecast

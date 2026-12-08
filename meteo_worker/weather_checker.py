from datetime import timedelta
from django.utils import timezone

from dont_be_late_management.models import Calendar, GuessLog, Meteo
from meteo_worker.delay_calculator import compute_delay
from meteo_worker.weather_api import fetch_forecast, parse_day_forecasts

#Meteo function 
def check_tomorrow():
    today = timezone.localdate()
    tomorrow = today + timedelta(days=1)

    #Delete old data
    Meteo.objects.filter(day__lt=today).delete()

    #Add weather delay in GuessLog
    for calendar in Calendar.objects.all():
        event = calendar.get_first_event_of(tomorrow)
        if event is None or event.location is None or not event.location.postal:
            continue

        department = event.location.postal.strip()[:2]
        event_hour = timezone.localtime(event.starting_time).hour

        forecast = find_forecast(department, tomorrow, event_hour)
        if forecast is None:
            continue

        delay, cause = compute_delay(forecast)
        
        GuessLog.objects.create(
            event=event,
            guessed_delay=round(delay),
            reason=cause,
            guess_time=timezone.now(),
        )
       

#Return forecast(meteo) depending on department, day and hour
def find_forecast(department, day, hour):
    forecast = Meteo.objects.filter(department=department, day=day, hour=hour).first()
    if forecast is not None:
        return forecast

    raw_data = fetch_forecast(department, day)
    if raw_data is None:
        return None

    hourly_rows = parse_day_forecasts(raw_data)
    if not hourly_rows:
        return None

    selected = None
    for row in hourly_rows:
        meteo = Meteo.objects.create(
            department=department,
            day=day,
            hour=row["hour"],
            weather_code=row["weather_code"],
            label=row["label"],
            temperature=row["temperature"],
            humidity=row["humidity"],
            precipitation=row["precipitation"],
            snowfall=row["snowfall"],
            wind_gusts=row["wind_gusts"],
        )
        if meteo.hour == hour:
            selected = meteo

    return selected

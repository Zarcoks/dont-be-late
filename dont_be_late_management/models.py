# models.py
from datetime import timedelta, datetime, time

from django.utils import timezone
from django.contrib.auth.models import User
from django.db import models


# Imported RATP data for stops
class Stop(models.Model):
    stop_id = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=255)
    routes = models.ManyToManyField("Route", related_name="stops", blank=True)

    def __str__(self):
        return self.name


# Imported RATP data for lines
class Route(models.Model):
  route_id = models.CharField(max_length=100, unique=True) # ex: IDFM:C01742
  display_name = models.CharField(max_length=500)
  short_name = models.CharField(max_length=50) # ex: "A", "1"
  long_name = models.CharField(max_length=255)  # ex: "Cergy-le-Haut <> Marne-la-Vallée"
  route_type = models.IntegerField()  # 0 = tram, 1 = metro, 2 = RER, 3 = bus

  def __str__(self):
      return self.display_name


class Location(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="locations",)
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=500)
    city = models.CharField(max_length=100)
    postal = models.CharField(max_length=20)
    lattitude = models.FloatField()
    longitude = models.FloatField()
    is_deleted = models.BooleanField(default=False)
    is_default = models.BooleanField(default=False) # considered as Home ?

    def __str__(self):
        return "[" + self.user.username + "] " + self.name


class Calendar(models.Model):
    user = models.OneToOneField(to=User, on_delete=models.CASCADE, related_name="calendar",)
    name = models.CharField(max_length=255)
    url = models.URLField(max_length=2048)
    last_update = models.DateTimeField(default=timezone.now)
    default_location = models.ForeignKey(Location, on_delete=models.PROTECT, null=True)

    def __str__(self):
        return self.name

    # Returns None if no event tomorrow, date should be timezone.locatime
    def get_first_event_of(self, date):
        start = datetime.combine(date, time(0, 0, 0))
        start = timezone.make_aware(start)

        end = start + timedelta(days=1)

        events = self.events.filter(
            starting_time__gte=start,
            starting_time__lt=end
        )

        events_tries = events.order_by("starting_time")

        return events_tries.first()


class CalendarEvent(models.Model):
    uid = models.CharField(max_length=255)
    calendar = models.ForeignKey(
        Calendar,
        on_delete=models.CASCADE,
        related_name="events",
    )
    starting_time = models.DateTimeField()
    ending_time = models.DateTimeField()
    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        null=True
    )
    is_location_configured_manually = models.BooleanField(default=False)
    event_title = models.CharField(max_length=500)
    raw_location = models.CharField(max_length=500, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["calendar", "uid"], name="unique_event_per_calendar")]


class BestTripChoice(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="best_trips",)
    target_day = models.DateField()
    transport_duration = models.PositiveIntegerField(default=0)
    disruption_duration = models.PositiveIntegerField(default=0)
    disruption_cause = models.CharField(max_length=255, blank=True, default="")
    advised_trip = models.CharField(max_length=500) # May be replaced by data model to open more possibilites ("RER A (Nanterre-pref --> Gare de lyon)...")

    origin_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="best_trips_from",
    )
    arrival_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="best_trips_to"
    )

    @property
    def total_seconds(self):
        return self.transport_duration + self.disruption_duration

    @property
    def transport_minutes(self):
        return round(self.transport_duration / 60)

    @property
    def disruption_minutes(self):
        return round(self.disruption_duration / 60)

    @property
    def total_minutes(self):
        return round(self.total_seconds / 60)

    @property
    # This format the time in hour and minutes
    def total_formatted_hm(self):
        hours, remainder = divmod(self.total_seconds, 3600)
        minutes = round(remainder / 60)
        if minutes == 60:
            hours += 1
            minutes = 0
        if hours > 0:
            return f"{hours:02d}h{minutes:02d}"
        return f"{minutes}min"

    @property
    # This format the advised trip into a table (one line per correspondance)
    def trip_steps(self):
        if not self.advised_trip:
            return []
        return [step.strip() for step in self.advised_trip.split("|") if step.strip()]


class Trip(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="trips", )
    origin_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="trips_from",
    )
    arrival_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="trips_to"
    )
    duration = models.PositiveIntegerField(default=0)
    #TODO : make the calculation of the duration automatic

    def __str__(self):
        return f"{self.origin_location.name} → {self.arrival_location.name}"


class TripLine(models.Model):
    trip = models.ForeignKey(
        Trip,
        on_delete=models.CASCADE,
        related_name="transfers"
    )
    route = models.ForeignKey(Route, on_delete=models.DO_NOTHING, related_name="trips")
    origin_stop = models.ForeignKey(Stop, on_delete=models.DO_NOTHING, related_name="trips_from")
    arrival_stop = models.ForeignKey(Stop, on_delete=models.DO_NOTHING, related_name="trips_to")


class GuessLog(models.Model):
    event = models.ForeignKey(
        CalendarEvent,
        on_delete=models.CASCADE,
    )
    guessed_delay = models.IntegerField()
    guess_time = models.DateTimeField() # The time when the guess has been done
    reason = models.CharField(max_length=255, blank=True)


class Meteo(models.Model):
    department = models.CharField(max_length=3)  
    day = models.DateField()                     
    hour = models.IntegerField(default=0)
    label = models.CharField(max_length=100, default="")
    weather_code = models.IntegerField(default=0)
    temperature = models.FloatField(default=0.0)
    humidity = models.FloatField(default=0.0)
    precipitation = models.FloatField(default=0.0)
    snowfall = models.FloatField(default=0.0)
    wind_gusts = models.FloatField(default=0.0)

    class Meta:
        indexes = [models.Index(fields=["day", "department", "hour"])]
        constraints = [
            models.UniqueConstraint(
                fields=["department", "day", "hour"],
                name="unique_meteo_per_department_day_hour",
            )
        ]

    def __str__(self):
        return f"{self.day} {self.hour:02d}h - dept {self.department} ({self.label})"
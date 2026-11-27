# models.py
from django.utils import timezone
from django.contrib.auth.models import User
from django.db import models


class Location(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="locations",)
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=500)
    city = models.CharField(max_length=100)
    postal = models.CharField(max_length=20)
    is_deleted = models.BooleanField(default=False)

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
    event_title = models.CharField(max_length=500)
    raw_location = models.CharField(max_length=500, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["calendar", "uid"], name="unique_event_per_calendar")]


class Trip(models.Model):
    priority = models.IntegerField(default=0) # The way to order the trips you prefer
    target_duration = models.PositiveIntegerField()
    doubt_calculus = models.PositiveIntegerField(default=0) # Should be calculated by the app (for ex 15mn * nb_transport_changes)
    origin_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="trips_from"
    )
    arrival_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="trips_to"
    )


class Line(models.Model):
    trip = models.ForeignKey(
        Trip,
        on_delete=models.CASCADE,
    )
    line_id = models.CharField(max_length=255)
    origin_stop = models.CharField(max_length=255)
    arrival_stop = models.CharField(max_length=255)


class GuessLog(models.Model):
    event = models.ForeignKey(
        CalendarEvent,
        on_delete=models.CASCADE,
    )
    guessed_delay = models.IntegerField()
    guess_time = models.DateTimeField() # The time when the guess has been done
    reason = models.CharField(max_length=255, blank=True)


class Meteo(models.Model):
    """Météo simulée gardée en cache pour ne pas la recalculer pour un même lieu."""
    postal = models.CharField(max_length=20)     # code postal, ex : 91000
    department = models.CharField(max_length=3)  # code département, ex : 91
    day = models.DateField()                     # jour de la prévision
    data = models.JSONField()                    # dictionnaire météo simulé
    fetched_at = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [models.Index(fields=["day", "department"])]
        verbose_name_plural = "météos"

    def __str__(self):
        return f"{self.day} - {self.postal}"
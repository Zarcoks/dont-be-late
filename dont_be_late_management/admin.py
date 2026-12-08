from django.contrib import admin
from dont_be_late_management.models import *

# Register your models here.
admin.site.register(Calendar)
admin.site.register(Location)
admin.site.register(CalendarEvent)
admin.site.register(GuessLog)
admin.site.register(BestTripChoice)


@admin.register(Meteo)
class MeteoAdmin(admin.ModelAdmin):
    list_display = ("day", "hour", "department", "label", "temperature", "precipitation", "wind_gusts")
    list_filter = ("department", "day", "label")
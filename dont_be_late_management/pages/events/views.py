from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views import View
from calendar_worker.synchroniser import synchronise_one_calendar
from dont_be_late_management.models import Calendar, CalendarEvent, Location
from dont_be_late_management.pages.events.forms import CalendarForm, EventEditForm, LocationForm


def get_user_locations(user):
    return Location.objects.filter(user=user, is_deleted=False).order_by("-is_default", "name")


@login_required
def event_dashboard(request):
    calendar = Calendar.objects.filter(user=request.user).first()
    events = None
    if calendar:
        events = calendar.events.filter(starting_time__gte=timezone.now()).order_by("starting_time")[:21]
    return render(
        request,
        "dont_be_late_management/events/events.html",
        {
            "calendar": calendar,
            "events": events,
            "locations": get_user_locations(request.user),
            "location_form": None,
        },
    )

class EditCalendarView(LoginRequiredMixin, View):
    def get(self, request):
        calendar = Calendar.objects.filter(user=request.user).first()
        form = CalendarForm(instance=calendar, user=request.user)
        return render(
            request,
            "dont_be_late_management/events/calendar.html",
            {"form": form, "calendar": calendar},
        )

    def post(self, request):
        calendar = Calendar.objects.filter(user=request.user).first()
        previous_url = calendar.url if calendar else None

        form = CalendarForm(request.POST, instance=calendar, user=request.user)
        if form.is_valid():
            new_url = form.cleaned_data["url"]
            url_changed = new_url != previous_url

            calendar = form.save(commit=False)
            calendar.user = request.user
            calendar.save()

            if url_changed:
                calendar.events.all().delete()

            synchronise_one_calendar(calendar)
            return redirect("event_dashboard")

        return render(
            request,
            "dont_be_late_management/events/calendar.html",
            {"form": form, "calendar": calendar},
        )

class EventEdit(LoginRequiredMixin, View):
    def get(self, request, pk):
        event = get_object_or_404(CalendarEvent, pk=pk)
        form = EventEditForm(instance=event, user=request.user)
        return render(request, 'dont_be_late_management/events/partials/event_form.html', {
            'event': event,
            'form': form,
        })

    def post(self, request, pk):
        event = get_object_or_404(CalendarEvent, pk=pk)
        form = EventEditForm(request.POST, instance=event, user=request.user)
        if form.is_valid():
            form.save()
            return render(request, 'dont_be_late_management/events/partials/event_row.html', {
                'event': event,
            })
        return render(request, 'dont_be_late_management/events/partials/event_form.html', {
            'event': event,
            'form': form,
        })


def cancel_edit_event(request, pk):
    event = get_object_or_404(CalendarEvent, pk=pk)
    return HttpResponse("")


@login_required
def new_location_form(request):
    return render(
        request,
        "dont_be_late_management/events/partials/location_form.html",
        {"location_form": LocationForm()},
    )


@login_required
def add_location(request):
    form = LocationForm(request.POST, user=request.user)
    if form.is_valid():
        form.save()
        return render(
            request,
            "dont_be_late_management/events/partials/location_panel.html",
            {
                "locations": get_user_locations(request.user),
                "location_form": None,
            },
        )

    return render(
        request,
        "dont_be_late_management/events/partials/location_panel.html",
        {
            "locations": get_user_locations(request.user),
            "location_form": form,
        },
    )


@login_required
def delete_location(request, location_id):
    location = get_object_or_404(Location, id=location_id, user=request.user, is_deleted=False)
    location.is_deleted = True
    location.save(update_fields=["is_deleted"])

    return render(
        request,
        "dont_be_late_management/events/partials/location_panel.html",
        {
            "locations": get_user_locations(request.user),
        },
    )
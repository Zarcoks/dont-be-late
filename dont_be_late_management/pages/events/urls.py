from django.urls import path
from . import views

urlpatterns = [
    path("", views.event_dashboard, name="event_dashboard"),
    path("calendar/", views.EditCalendarView.as_view(), name="calendar"),
    path("<int:pk>/edit", views.EventEdit.as_view(), name="edit_event"),
    path("<int:pk>/cancel", views.cancel_edit_event, name="cancel_edit_event"),
    path("locations/new/", views.new_location_form, name="new_location_form"),
    path("locations/add/", views.add_location, name="add_location"),
    path("locations/<int:location_id>/delete/", views.delete_location, name="delete_location"),
]

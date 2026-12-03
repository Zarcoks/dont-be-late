from django import forms
import requests
from dont_be_late_management.models import Calendar, CalendarEvent, Location


class CalendarForm(forms.ModelForm):
    default_location = forms.ModelChoiceField(
        queryset=Location.objects.none(),
        required=True,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Calendar
        fields = ["name", "url", "default_location"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "url": forms.URLInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["default_location"].queryset = Location.objects.filter(
                user=user,
                is_deleted=False,
            )

    def clean_url(self):
        url = self.cleaned_data["url"]
        try:
            response = requests.get(url, timeout=10)
        except requests.RequestException:
            raise forms.ValidationError("Impossible to reach this url.")
        if not response.text.startswith("BEGIN:VCALENDAR"):
            raise forms.ValidationError("This url does not return an .ics calendar.")
        return url


class EventEditForm(forms.ModelForm):
    class Meta:
        model = CalendarEvent
        fields = ['location']
        widgets = {
            'location': forms.Select(attrs={'class': 'form-select form-select-sm'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['location'].queryset = Location.objects.filter(is_deleted=False)
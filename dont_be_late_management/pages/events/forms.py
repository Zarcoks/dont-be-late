from django import forms
import requests
from dont_be_late_management.models import Calendar, CalendarEvent, Location
from dont_be_late_management.pages.events.services import geocode_address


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

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['location'].required = False
        if user is not None:
            self.fields['location'].queryset = Location.objects.filter(is_deleted=False, user=user)

    def save(self, commit=True):
        instance = super().save(commit=False)
        if 'location' in self.changed_data:
            instance.is_location_configured_manually = True
        if commit:
            instance.save()
        return instance


class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ["name", "address", "postal", "city", "is_default"]
        labels = {
            "is_default": "Default location",
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user


    def clean(self):
        cleaned_data = super().clean()
        address = cleaned_data.get("address")
        postal = cleaned_data.get("postal")
        city = cleaned_data.get("city")

        coords = geocode_address(address=address, postal=postal, city=city)
        if coords is None:
            raise forms.ValidationError("Address not found.")

        cleaned_data["lattitude"], cleaned_data["longitude"] = coords
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.lattitude = self.cleaned_data["lattitude"]
        instance.longitude = self.cleaned_data["longitude"]

        if self.user is not None and not instance.user_id:
            instance.user = self.user

        if commit:
            if instance.is_default and self.user is not None:
                qs = Location.objects.filter(
                    user=self.user,
                    is_deleted=False,
                    is_default=True,
                )
                if instance.pk:
                    qs = qs.exclude(pk=instance.pk)
                qs.update(is_default=False)

            instance.save()

        return instance
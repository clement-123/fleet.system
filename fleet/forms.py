from django import forms

from .models import Delivery, FuelRecord, LocationUpdate
from .permissions import visible_lorries, visible_trips


class DeliveryForm(forms.ModelForm):
    class Meta:
        model = Delivery
        fields = ["trip", "destination", "bales"]

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["trip"].queryset = visible_trips(user).select_related("lorry", "driver")


class FuelForm(forms.ModelForm):
    class Meta:
        model = FuelRecord
        fields = ["lorry", "fuel_level"]

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["lorry"].queryset = visible_lorries(user)


class LocationForm(forms.ModelForm):
    class Meta:
        model = LocationUpdate
        fields = ["lorry", "location", "status"]

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["lorry"].queryset = visible_lorries(user)

from django import forms

from .models import Device


class DeviceFilterForm(forms.Form):
    search = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.SearchInput(attrs={"placeholder": "Name, ID, IP or location"}),
    )
    device_type = forms.ChoiceField(
        label="Device type", required=False, choices=[("", "All types"), *Device.Type.choices],
    )
    status = forms.ChoiceField(
        required=False, choices=[("", "All statuses"), *Device.Status.choices],
    )

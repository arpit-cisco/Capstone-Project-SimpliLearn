from django.db.models import Count, Q
from django.shortcuts import render

from .forms import DeviceFilterForm
from .models import Device


def dashboard(request):
    metrics = Device.objects.aggregate(
        total=Count("pk"),
        online=Count("pk", filter=Q(status=Device.Status.ONLINE)),
        offline=Count("pk", filter=Q(status=Device.Status.OFFLINE)),
        locations=Count("location", distinct=True),
    )
    return render(request, "devices/dashboard.html", {
        "metrics": metrics,
        "devices": Device.objects.all()[:6],
    })


def device_list(request):
    form = DeviceFilterForm(request.GET)
    form.is_valid()
    filters = form.cleaned_data
    devices = Device.objects.all()

    if search := filters.get("search"):
        devices = devices.filter(
            Q(device_name__icontains=search)
            | Q(device_id__icontains=search)
            | Q(ip_address__icontains=search)
            | Q(location__icontains=search)
        )
    if device_type := filters.get("device_type"):
        devices = devices.filter(device_type=device_type)
    if status := filters.get("status"):
        devices = devices.filter(status=status)

    return render(request, "devices/device_list.html", {
        "devices": list(devices),
        "form": form,
        "has_filters": any(filters.values()),
    })

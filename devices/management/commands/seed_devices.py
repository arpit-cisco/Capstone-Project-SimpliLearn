from django.core.management.base import BaseCommand
from django.db import transaction

from devices.models import Device


DEMO_DEVICES = (
    ("CHE-R01", "Chennai Edge Router", Device.Type.ROUTER, "192.168.10.1", Device.Status.OFFLINE, "Chennai"),
    ("CHE-S01", "Chennai Access Switch", Device.Type.SWITCH, "192.168.10.11", Device.Status.ONLINE, "Chennai"),
    ("CHE-V01", "Chennai Application Server", Device.Type.SERVER, "192.168.10.21", Device.Status.ONLINE, "Chennai"),
    ("BLR-R01", "Bengaluru Transit Router", Device.Type.ROUTER, "192.168.20.1", Device.Status.ONLINE, "Bengaluru"),
    ("BLR-S01", "Bengaluru Floor Switch", Device.Type.SWITCH, "192.168.20.11", Device.Status.ONLINE, "Bengaluru"),
    ("BLR-V01", "Bengaluru File Server", Device.Type.SERVER, "192.168.20.21", Device.Status.OFFLINE, "Bengaluru"),
    ("HYD-R01", "Hyderabad Branch Router", Device.Type.ROUTER, "192.168.30.1", Device.Status.OFFLINE, "Hyderabad"),
    ("HYD-S01", "Hyderabad Core Switch", Device.Type.SWITCH, "192.168.30.11", Device.Status.ONLINE, "Hyderabad"),
    ("HYD-V01", "Hyderabad Database Server", Device.Type.SERVER, "192.168.30.21", Device.Status.ONLINE, "Hyderabad"),
    ("CBE-R01", "Coimbatore Gateway Router", Device.Type.ROUTER, "192.168.40.1", Device.Status.ONLINE, "Coimbatore"),
    ("CBE-S01", "Coimbatore Distribution Switch", Device.Type.SWITCH, "192.168.40.11", Device.Status.OFFLINE, "Coimbatore"),
    ("CBE-V01", "Coimbatore Backup Server", Device.Type.SERVER, "192.168.40.21", Device.Status.ONLINE, "Coimbatore"),
    ("MUM-R01", "Mumbai WAN Router", Device.Type.ROUTER, "192.168.50.1", Device.Status.ONLINE, "Mumbai"),
    ("MUM-S01", "Mumbai Edge Switch", Device.Type.SWITCH, "192.168.50.11", Device.Status.ONLINE, "Mumbai"),
    ("MUM-V01", "Mumbai Monitoring Server", Device.Type.SERVER, "192.168.50.21", Device.Status.ONLINE, "Mumbai"),
)


class Command(BaseCommand):
    help = "Register the 15 NetPulse demo devices while preserving existing records."

    def handle(self, *args, **options):
        created = 0
        with transaction.atomic():
            for device_id, name, device_type, ip, status, location in DEMO_DEVICES:
                _, inserted = Device.objects.get_or_create(
                    device_id=device_id,
                    defaults={
                        "device_name": name,
                        "device_type": device_type,
                        "ip_address": ip,
                        "status": status,
                        "location": location,
                    },
                )
                created += int(inserted)
            total = Device.objects.count()

        self.stdout.write(f"Demo devices created={created} existing={len(DEMO_DEVICES) - created} total={total}")

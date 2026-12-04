from collections import Counter
from io import StringIO
from ipaddress import ip_address

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Device


def seed():
    output = StringIO()
    call_command("seed_devices", stdout=output)
    return output.getvalue()


class SeedDevicesTests(TestCase):
    def test_seed_counts_locations_status_and_repeatability(self):
        self.assertIn("created=15 existing=0 total=15", seed())
        before = list(Device.objects.values())
        self.assertIn("created=0 existing=15 total=15", seed())
        self.assertEqual(list(Device.objects.values()), before)

        self.assertEqual(Counter(Device.objects.values_list("device_type", flat=True)),
                         {kind: 5 for kind in Device.Type.values})
        self.assertEqual(Counter(Device.objects.values_list("status", flat=True)), {
            Device.Status.ONLINE: 11, Device.Status.OFFLINE: 4,
        })
        self.assertEqual(set(Device.objects.values_list("location", flat=True)),
                         {"Chennai", "Bengaluru", "Hyderabad", "Coimbatore", "Mumbai"})
        self.assertTrue(all(ip_address(ip).is_private for ip in Device.objects.values_list("ip_address", flat=True)))

    def test_existing_records_are_preserved_even_when_a_demo_id_collides(self):
        fields = {
            "device_name": "Learner equipment", "device_type": Device.Type.SWITCH,
            "ip_address": "10.10.13.4", "status": Device.Status.ONLINE, "location": "User site",
        }
        Device.objects.create(device_id="CHE-R01", **fields)
        Device.objects.create(device_id="LEARNER-01", **fields)
        before = list(Device.objects.filter(device_id__in=["CHE-R01", "LEARNER-01"]).values())

        self.assertIn("created=14 existing=1 total=16", seed())
        self.assertIn("created=0 existing=15 total=16", seed())
        self.assertEqual(list(Device.objects.filter(device_id__in=["CHE-R01", "LEARNER-01"]).values()), before)

    def test_seeded_dashboard_and_inventory_use_the_same_data(self):
        seed()
        dashboard = self.client.get(reverse("devices:dashboard"))
        self.assertEqual(dashboard.context["metrics"], {"total": 15, "online": 11, "offline": 4, "locations": 5})
        result = self.client.get(reverse("devices:inventory"), {
            "search": "chennai", "device_type": Device.Type.ROUTER, "status": Device.Status.OFFLINE,
        })
        self.assertEqual([row.device_id for row in result.context["devices"]], ["CHE-R01"])
        self.assertEqual(Device.objects.count(), 15)


class SeededAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(username="test-admin")
        seed()

    def test_admin_search_and_filters(self):
        self.client.force_login(self.admin)
        url = reverse("admin:devices_device_changelist")
        for query, expected in [
            ({"q": "192.168.10.1"}, 2),
            ({"q": "CHE-R01"}, 1),
            ({"q": "Chennai Edge Router"}, 1),
            ({"device_type__exact": Device.Type.ROUTER, "status__exact": Device.Status.OFFLINE}, 2),
        ]:
            with self.subTest(query=query):
                page = self.client.get(url, query)
                self.assertEqual(page.status_code, 200)
                self.assertEqual(page.context["cl"].result_count, expected)

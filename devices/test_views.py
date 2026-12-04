from django.test import TestCase
from django.urls import reverse

from .models import Device


class EmptyInventoryTests(TestCase):
    def test_dashboard_has_four_zero_metrics(self):
        page = self.client.get(reverse("devices:dashboard"))
        self.assertEqual(page.context["metrics"], {
            "total": 0, "online": 0, "offline": 0, "locations": 0,
        })
        self.assertContains(page, "No devices have been registered yet.")

    def test_empty_inventory_has_filter_controls_and_admin_add_link(self):
        page = self.client.get(reverse("devices:inventory"))
        self.assertContains(page, "No devices have been registered yet.")
        self.assertContains(page, "Apply filters")
        self.assertContains(page, "Clear filters")
        add_url = reverse("admin:devices_device_add")
        self.assertContains(page, f'href="{add_url}"')
        self.assertRedirects(self.client.get(add_url), f"{reverse('admin:login')}?next={add_url}")


class InventoryViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        Device.objects.bulk_create([
            Device(device_id="CHE-R01", device_name="Core Router", device_type=Device.Type.ROUTER,
                   ip_address="192.168.10.1", location="Chennai"),
            Device(device_id="CHE-V01", device_name="Office Server", device_type=Device.Type.SERVER,
                   ip_address="192.168.10.2", location="Chennai", status=Device.Status.OFFLINE),
            Device(device_id="BLR-S01", device_name="Access Switch", device_type=Device.Type.SWITCH,
                   ip_address="192.168.20.1", location="Bengaluru"),
        ])

    def setUp(self):
        self.inventory = reverse("devices:inventory")

    def test_dashboard_calculates_counts_and_distinct_locations(self):
        page = self.client.get(reverse("devices:dashboard"))
        self.assertEqual(page.context["metrics"], {
            "total": 3, "online": 2, "offline": 1, "locations": 2,
        })

    def test_inventory_lists_devices_and_fields_in_id_order(self):
        page = self.client.get(self.inventory)
        self.assertEqual([device.device_id for device in page.context["devices"]],
                         ["BLR-S01", "CHE-R01", "CHE-V01"])
        for value in ("Core Router", "192.168.10.1", "Chennai", "Offline", "Created"):
            self.assertContains(page, value)

    def test_search_matches_name_id_ip_and_location(self):
        cases = {
            "core router": ["CHE-R01"],
            "blr-s01": ["BLR-S01"],
            "192.168.10.": ["CHE-R01", "CHE-V01"],
            "chennai": ["CHE-R01", "CHE-V01"],
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                page = self.client.get(self.inventory, {"search": f" {query} "})
                self.assertEqual([device.device_id for device in page.context["devices"]], expected)

    def test_type_and_status_filters_can_combine_with_search(self):
        page = self.client.get(self.inventory, {
            "search": "Chennai", "status": Device.Status.OFFLINE, "device_type": Device.Type.SERVER,
        })
        self.assertEqual([device.device_id for device in page.context["devices"]], ["CHE-V01"])
        self.assertContains(page, "Filtered results")
        self.assertEqual(Device.objects.count(), 3)

    def test_no_matches_and_invalid_choices_have_feedback(self):
        empty = self.client.get(self.inventory, {"search": "does not exist"})
        self.assertContains(empty, "No devices match your filters.")
        invalid = self.client.get(self.inventory, {"device_type": "Unknown", "status": Device.Status.ONLINE})
        self.assertTrue(invalid.context["form"].errors["device_type"])
        self.assertEqual([device.status for device in invalid.context["devices"]], [Device.Status.ONLINE] * 2)

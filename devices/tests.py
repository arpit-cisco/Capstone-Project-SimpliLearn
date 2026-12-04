from django.contrib import admin
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import SimpleTestCase, TestCase

from .admin import DeviceAdmin
from .models import Device


class DeviceModelTests(TestCase):
    def setUp(self):
        self.fields = {
            "device_id": "RTR-101",
            "device_name": "Chennai Core Router",
            "device_type": Device.Type.ROUTER,
            "ip_address": "192.168.10.1",
            "location": "Chennai",
        }

    def test_default_status_and_creation_timestamp(self):
        device = Device.objects.create(**self.fields)
        self.assertEqual(device.status, Device.Status.ONLINE)
        self.assertIsNotNone(device.created_at)

    def test_device_id_is_unique(self):
        Device.objects.create(**self.fields)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Device.objects.create(**self.fields)

    def test_string_representation(self):
        self.assertEqual(str(Device(**self.fields)), "RTR-101 · Chennai Core Router")

    def test_ip_validation_accepts_ipv6_and_rejects_invalid_address(self):
        device = Device(**{**self.fields, "ip_address": "fd00::1"})
        device.full_clean()
        device.ip_address = "999.0.0.1"
        with self.assertRaises(ValidationError):
            device.full_clean()


class DeviceAdminTests(SimpleTestCase):
    def test_device_registered_with_inventory_columns_search_and_filters(self):
        registered = admin.site.get_model_admin(Device)
        self.assertIsInstance(registered, DeviceAdmin)
        self.assertEqual(registered.list_display, (
            "device_id", "device_name", "device_type", "ip_address", "status", "location",
        ))
        self.assertEqual(registered.search_fields, ("device_id", "device_name", "ip_address"))
        self.assertEqual(registered.list_filter, ("device_type", "status"))
        self.assertEqual(registered.ordering, ("device_id",))

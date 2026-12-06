from django.contrib.auth import get_user_model
from django.test import TestCase

from .forms import DeliveryForm, FuelForm
from .models import DriverProfile, FuelRecord, Lorry, Trip


class FleetManagementTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.driver = user_model.objects.create_user(
            username="driver",
            password="test-password",
            first_name="Fleet",
            last_name="Driver",
        )
        self.lorry = Lorry.objects.create(registration_number="KDA 214K")
        self.other_lorry = Lorry.objects.create(registration_number="KCT 580M")
        DriverProfile.objects.create(user=self.driver, lorry=self.lorry)
        self.trip = Trip.objects.create(lorry=self.lorry, driver=self.driver)
        self.other_trip = Trip.objects.create(lorry=self.other_lorry, driver=self.driver)

    def test_driver_forms_only_include_assigned_lorry_and_trips(self):
        self.assertEqual(list(FuelForm(user=self.driver).fields["lorry"].queryset), [self.lorry])
        self.assertEqual(list(DeliveryForm(user=self.driver).fields["trip"].queryset), [self.trip])

    def test_fuel_record_updates_dashboard_lorry_level(self):
        FuelRecord.objects.create(lorry=self.lorry, fuel_level=20, recorded_by=self.driver)
        self.lorry.refresh_from_db()

        self.assertEqual(self.lorry.fuel_level, 20)
        self.assertTrue(self.lorry.is_low_fuel)

    def test_dashboard_renders_fleet_from_database(self):
        self.client.force_login(self.driver)

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.lorry.registration_number)
        self.assertNotContains(response, "KDG 071T")

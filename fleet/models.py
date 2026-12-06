from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class Lorry(models.Model):
    class Status(models.TextChoices):
        ROAD = "road", "On the road"
        OFFLOADING = "offloading", "Offloading"
        PARKED = "parked", "Parked"

    registration_number = models.CharField(max_length=20, unique=True)
    current_location = models.CharField(max_length=200, default="Not reported")
    fuel_level = models.PositiveSmallIntegerField(
        default=100,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PARKED)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_low_fuel(self):
        return self.fuel_level < 25

    def __str__(self):
        return self.registration_number


class DriverProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="driver_profile",
    )
    lorry = models.OneToOneField(
        Lorry,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="driver_profile",
    )
    phone = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.get_username()


class Destination(models.Model):
    name = models.CharField(max_length=120, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Trip(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"

    lorry = models.ForeignKey(Lorry, on_delete=models.PROTECT, related_name="trips")
    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="fleet_trips",
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    started_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.lorry} - {self.driver} ({self.get_status_display()})"


class Delivery(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.PROTECT, related_name="deliveries")
    destination = models.ForeignKey(
        Destination,
        on_delete=models.PROTECT,
        related_name="deliveries",
    )
    bales = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    delivered_at = models.DateTimeField(auto_now_add=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="recorded_deliveries",
    )

    class Meta:
        ordering = ["-delivered_at"]

    def __str__(self):
        return f"{self.bales} bales to {self.destination}"


class FuelRecord(models.Model):
    lorry = models.ForeignKey(Lorry, on_delete=models.CASCADE, related_name="fuel_records")
    fuel_level = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    recorded_at = models.DateTimeField(auto_now_add=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="recorded_fuel_updates",
    )

    class Meta:
        ordering = ["-recorded_at"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        Lorry.objects.filter(pk=self.lorry_id).update(fuel_level=self.fuel_level)

    def __str__(self):
        return f"{self.lorry}: {self.fuel_level}%"


class LocationUpdate(models.Model):
    lorry = models.ForeignKey(Lorry, on_delete=models.CASCADE, related_name="location_updates")
    location = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=Lorry.Status.choices)
    recorded_at = models.DateTimeField(auto_now_add=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="recorded_location_updates",
    )

    class Meta:
        ordering = ["-recorded_at"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        Lorry.objects.filter(pk=self.lorry_id).update(
            current_location=self.location,
            status=self.status,
        )

    def __str__(self):
        return f"{self.lorry}: {self.location}"

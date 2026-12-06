from django.contrib import admin

from .models import (
    Delivery,
    Destination,
    DriverProfile,
    FuelRecord,
    LocationUpdate,
    Lorry,
    Trip,
)


@admin.register(Lorry)
class LorryAdmin(admin.ModelAdmin):
    list_display = ("registration_number", "status", "fuel_level", "is_active")
    list_filter = ("status", "is_active")
    search_fields = ("registration_number", "current_location")


@admin.register(DriverProfile)
class DriverProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "lorry", "phone")
    search_fields = ("user__username", "user__first_name", "user__last_name")


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ("lorry", "driver", "status", "started_at")
    list_filter = ("status",)
    search_fields = ("lorry__registration_number", "driver__username")


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ("trip", "destination", "bales", "delivered_at", "recorded_by")
    list_filter = ("destination", "delivered_at")
    search_fields = ("trip__lorry__registration_number", "destination__name")


@admin.register(FuelRecord)
class FuelRecordAdmin(admin.ModelAdmin):
    list_display = ("lorry", "fuel_level", "recorded_at", "recorded_by")
    list_filter = ("recorded_at",)


@admin.register(LocationUpdate)
class LocationUpdateAdmin(admin.ModelAdmin):
    list_display = ("lorry", "location", "status", "recorded_at", "recorded_by")
    list_filter = ("status", "recorded_at")
    search_fields = ("lorry__registration_number", "location")

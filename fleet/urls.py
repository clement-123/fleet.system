from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("delivery/new/", views.delivery_create, name="delivery_create"),
    path("fuel/new/", views.fuel_create, name="fuel_create"),
    path("location/new/", views.location_create, name="location_create"),
]
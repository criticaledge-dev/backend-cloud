from django.urls import path

from .views import grayscale, health, resolution

urlpatterns = [
    path("health/", health, name="health"),
    path("get/resolution", resolution, name="resolution"),
    path("convert/grayscale", grayscale, name="grayscale"),
]

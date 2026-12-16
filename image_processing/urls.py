from django.urls import path

from .views import health, resolution

urlpatterns = [
    path("health/", health, name="health"),
    path("get/resolution", resolution, name="resolution"),
]

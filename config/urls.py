from django.urls import include, path

urlpatterns = [path("", include("image_processing.urls"))]

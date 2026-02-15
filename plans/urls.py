from django.urls import path
from . import views

urlpatterns = [
    path("", views.package_list, name="package_list"),
    path("destination/<int:destination_id>/", views.destination_packages, name="destination_packages"),
    path("<int:pk>/", views.package_detail, name="package_detail"),
    path("<int:pk>/book/", views.package_booking, name="package_booking"),
    path("booking/<int:booking_id>/success/", views.booking_success, name="booking_success"),
    path("my-bookings/", views.my_bookings, name="my_bookings"),
]

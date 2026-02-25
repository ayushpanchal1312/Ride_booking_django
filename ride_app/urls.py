from django import views
from django.urls import path
from .views import add_driver,add_vehicle, make_payment, create_ride,confirm_booking,complete_ride

urlpatterns = [
    path('add-driver/',add_driver),
    path('add-vehicle/',add_vehicle),
    path('create-ride/',create_ride),
    path('confirm-ride/<int:ride_id>/',confirm_booking),
    path('complete-ride/<int:ride_id>/',complete_ride),
    path('make-payment/', make_payment),
]
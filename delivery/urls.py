from django.urls import path
from . import views

urlpatterns = [
    path("rider/<int:rider_id>/set-online/", views.rider_set_online),
    path("info/<str:order_number>/", views.delivery_info),
]

from django.urls import path
from .views import NotificationListView, RiderLocationUpdateView

urlpatterns = [
    path('notifications/', NotificationListView.as_view(), name='notifications'),
    path('rider-location/update/', RiderLocationUpdateView.as_view(), name='rider-location-update'),
]

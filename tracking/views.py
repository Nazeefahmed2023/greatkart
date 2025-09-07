from rest_framework import generics, permissions
from .models import Notification, RiderLocation
from .serializers import NotificationSerializer, RiderLocationSerializer

# Notifications
class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

# Rider Location
class RiderLocationUpdateView(generics.UpdateAPIView):
    serializer_class = RiderLocationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        # Get or create rider location object for this order
        order_id = self.request.data.get('order')
        obj, created = RiderLocation.objects.get_or_create(
            rider=self.request.user,
            order_id=order_id
        )
        return obj

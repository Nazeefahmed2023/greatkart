from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Rider, Delivery

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def rider_set_online(request, rider_id):
    rider = get_object_or_404(Rider, id=rider_id)
    rider.is_online = request.data.get("is_online", True)
    rider.is_available = request.data.get("is_available", rider.is_available)
    if "latitude" in request.data: rider.latitude = request.data["latitude"]
    if "longitude" in request.data: rider.longitude = request.data["longitude"]
    rider.save()
    return Response({"message":"updated"})

@api_view(['GET'])
@permission_classes([AllowAny])
def delivery_info(request, order_number):
    try:
        d = Delivery.objects.select_related("rider","order").get(order__order_number=order_number)
    except Delivery.DoesNotExist:
        return Response({"error":"not found"}, status=404)
    return Response({
        "order_number": d.order.order_number,
        "status": d.status,
        "rider": {
            "id": d.rider.id if d.rider else None,
            "username": d.rider.user.username if d.rider else None,
            "latitude": d.rider.latitude if d.rider else None,
            "longitude": d.rider.longitude if d.rider else None,
        }
    })

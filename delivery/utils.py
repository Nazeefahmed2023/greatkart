from geopy.distance import geodesic
from .models import Rider, Delivery
from orders.models import Order

def assign_nearest_rider(order: Order):
    # candidates must be online, available and have lat/lng
    candidates = Rider.objects.filter(is_online=True, is_available=True).exclude(latitude=None).exclude(longitude=None)
    if not candidates.exists():
        # create Delivery row without rider so UI can show "waiting for rider"
        Delivery.objects.create(order=order, rider=None, status="ASSIGNED")
        return None

    # use drop coordinates from order (adjust if your field names differ)
    target = (order.drop_lat, order.drop_lng)
    nearest = min(candidates, key=lambda r: geodesic((r.latitude, r.longitude), target).meters)

    Delivery.objects.create(order=order, rider=nearest, status="ASSIGNED")
    order.status = "ASSIGNED"
    order.save(update_fields=["status"])

    nearest.is_available = False
    nearest.save(update_fields=["is_available"])
    return nearest

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Delivery, Rider

class OrderTrackingConsumer(AsyncWebsocketConsumer):
    """
    Room uses order_number: ws://HOST/ws/order/<order_number>/
    Rider sends: {"role":"rider","latitude":..., "longitude":...}
    Rider can also send status: {"role":"rider","status":"picked_up"}
    """

    async def connect(self):
        self.order_number = self.scope["url_route"]["kwargs"]["order_number"]
        self.room_group_name = f"order_{self.order_number}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        try:
            data = json.loads(text_data or "{}")
        except:
            return

        role = data.get("role")
        lat = data.get("latitude")
        lng = data.get("longitude")

        if role == "rider" and lat is not None and lng is not None:
            delivery = await self.get_delivery(self.order_number)
            if delivery and delivery.rider:
                await self.update_rider_location(delivery.rider.id, lat, lng)

            await self.channel_layer.group_send(
                self.room_group_name,
                {"type": "broadcast_location", "latitude": lat, "longitude": lng}
            )

        if role == "rider" and "status" in data:
            await self.update_delivery_status(self.order_number, data["status"])
            await self.channel_layer.group_send(
                self.room_group_name,
                {"type": "broadcast_status", "status": data["status"]}
            )

    async def broadcast_location(self, event):
        await self.send(text_data=json.dumps({
            "type": "location",
            "latitude": event["latitude"],
            "longitude": event["longitude"]
        }))

    async def broadcast_status(self, event):
        await self.send(text_data=json.dumps({
            "type": "status",
            "status": event["status"]
        }))

    @database_sync_to_async
    def get_delivery(self, order_number):
        try:
            return Delivery.objects.select_related("rider").get(order__order_number=order_number)
        except Delivery.DoesNotExist:
            return None

    @database_sync_to_async
    def update_rider_location(self, rider_id, lat, lng):
        Rider.objects.filter(id=rider_id).update(latitude=lat, longitude=lng)

    @database_sync_to_async
    def update_delivery_status(self, order_number, status):
        try:
            d = Delivery.objects.get(order__order_number=order_number)
            d.status = status
            d.save(update_fields=["status"])
            if status == "delivered" and d.rider:
                d.rider.is_available = True
                d.rider.save(update_fields=["is_available"])
        except Delivery.DoesNotExist:
            pass

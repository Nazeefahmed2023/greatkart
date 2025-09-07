from django.contrib import admin
from .models import Rider, Delivery

@admin.register(Rider)
class RiderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "is_online", "is_available", "latitude", "longitude")
    list_filter = ("is_online", "is_available")
    search_fields = ("user__username",)

@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "rider", "status", "updated_at")
    list_filter = ("status",)
    search_fields = ("order__order_number", "rider__user__username")

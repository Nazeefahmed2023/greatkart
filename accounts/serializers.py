from rest_framework import serializers
from .models import Account, UserProfile

# Serialize Account (User) data
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ['id', 'first_name', 'last_name', 'email', 'phone_number', 'username']

# Serialize UserProfile data
class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = UserProfile
        fields = ['user', 'address_line_1', 'address_line_2', 'city', 'state', 'country', 'profile_picture']
from orders.models import Order  # assuming you have an Order model

class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['id', 'user', 'order_number', 'status', 'created_at', 'updated_at' ]

# class OrderProductSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = OrderProduct
#         fields = ['id', 'order', 'product', 'quantity', 'price']
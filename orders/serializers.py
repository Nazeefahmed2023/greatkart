

from rest_framework import serializers
from .models import Order, Payment, OrderProduct
from carts.models import CartItem
from store.models import Product

# Serializer for Order Products
class OrderProductSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.product_name', read_only=True)
    product_price = serializers.FloatField(source='product.price', read_only=True)

    class Meta:
        model = OrderProduct
        fields = ['id', 'product', 'product_name', 'product_price', 'quantity', 'variations', 'ordered']


# Serializer for Payment
class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'payment_id', 'payment_method', 'amount_paid', 'status', 'created_at']


# Serializer for Orders
class OrderSerializer(serializers.ModelSerializer):
    order_products = OrderProductSerializer(many=True, read_only=True, source='orderproduct_set')
    payment = PaymentSerializer(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'user',
            'order_number',
            'first_name',
            'last_name',
            'phone',
            'email',
            'address_line_1',
            'address_line_2',
            'country',
            'state',
            'city',
            'order_note',
            'order_total',
            'tax',
            'ip',
            'is_ordered',
            'payment',
            'order_products',
            'created_at',
        ]

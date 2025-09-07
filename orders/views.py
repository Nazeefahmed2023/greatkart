# from django.shortcuts import render, redirect
# from django.http import HttpResponse, JsonResponse
# from carts.models import CartItem
# from .forms import OrderForm
# import datetime
# from .models import Order, Payment, OrderProduct
# import json
# from store.models import Product
# from django.core.mail import EmailMessage
# from django.template.loader import render_to_string


# def payments(request):
#     body = json.loads(request.body)
#     order = Order.objects.get(user=request.user, is_ordered=False, order_number=body['orderID'])

#     # Store transaction details inside Payment model
#     payment = Payment(
#         user = request.user,
#         payment_id = body['transID'],
#         payment_method = body['payment_method'],
#         amount_paid = order.order_total,
#         status = body['status'],
#     )
#     payment.save()

#     order.payment = payment
#     order.is_ordered = True
#     order.save()

#     # Move the cart items to Order Product table
#     cart_items = CartItem.objects.filter(user=request.user)

#     for item in cart_items:
#         orderproduct = OrderProduct()
#         orderproduct.order_id = order.id
#         orderproduct.payment = payment
#         orderproduct.user_id = request.user.id
#         orderproduct.product_id = item.product_id
#         orderproduct.quantity = item.quantity
#         orderproduct.product_price = item.product.price
#         orderproduct.ordered = True
#         orderproduct.save()

#         cart_item = CartItem.objects.get(id=item.id)
#         product_variation = cart_item.variations.all()
#         orderproduct = OrderProduct.objects.get(id=orderproduct.id)
#         orderproduct.variations.set(product_variation)
#         orderproduct.save()


#         # Reduce the quantity of the sold products
#         product = Product.objects.get(id=item.product_id)
#         product.stock -= item.quantity
#         product.save()

#     # Clear cart
#     CartItem.objects.filter(user=request.user).delete()

#     # Send order recieved email to customer
#     mail_subject = 'Thank you for your order!'
#     message = render_to_string('orders/order_recieved_email.html', {
#         'user': request.user,
#         'order': order,
#     })
#     to_email = request.user.email
#     send_email = EmailMessage(mail_subject, message, to=[to_email])
#     send_email.send()

#     # Send order number and transaction id back to sendData method via JsonResponse
#     data = {
#         'order_number': order.order_number,
#         'transID': payment.payment_id,
#     }
#     return JsonResponse(data)

# def place_order(request, total=0, quantity=0,):
#     current_user = request.user

#     # If the cart count is less than or equal to 0, then redirect back to shop
#     cart_items = CartItem.objects.filter(user=current_user)
#     cart_count = cart_items.count()
#     if cart_count <= 0:
#         return redirect('store')

#     grand_total = 0
#     tax = 0
#     for cart_item in cart_items:
#         total += (cart_item.product.price * cart_item.quantity)
#         quantity += cart_item.quantity
#     tax = (2 * total)/100
#     grand_total = total + tax

#     if request.method == 'POST':
#         form = OrderForm(request.POST)
#         if form.is_valid():
#             # Store all the billing information inside Order table
#             data = Order()
#             data.user = current_user
#             data.first_name = form.cleaned_data['first_name']
#             data.last_name = form.cleaned_data['last_name']
#             data.phone = form.cleaned_data['phone']
#             data.email = form.cleaned_data['email']
#             data.address_line_1 = form.cleaned_data['address_line_1']
#             data.address_line_2 = form.cleaned_data['address_line_2']
#             data.country = form.cleaned_data['country']
#             data.state = form.cleaned_data['state']
#             data.city = form.cleaned_data['city']
#             data.order_note = form.cleaned_data['order_note']
#             data.order_total = grand_total
#             data.tax = tax
#             data.ip = request.META.get('REMOTE_ADDR')
#             data.save()
#             # Generate order number
#             yr = int(datetime.date.today().strftime('%Y'))
#             dt = int(datetime.date.today().strftime('%d'))
#             mt = int(datetime.date.today().strftime('%m'))
#             d = datetime.date(yr,mt,dt)
#             current_date = d.strftime("%Y%m%d") #20210305
#             order_number = current_date + str(data.id)
#             data.order_number = order_number
#             data.save()

#             order = Order.objects.get(user=current_user, is_ordered=False, order_number=order_number)
#             context = {
#                 'order': order,
#                 'cart_items': cart_items,
#                 'total': total,
#                 'tax': tax,
#                 'grand_total': grand_total,
#             }
#             return render(request, 'orders/payments.html', context)
#     else:
#         return redirect('checkout')


# def order_complete(request):
#     order_number = request.GET.get('order_number')
#     transID = request.GET.get('payment_id')

#     try:
#         order = Order.objects.get(order_number=order_number, is_ordered=True)
#         ordered_products = OrderProduct.objects.filter(order_id=order.id)

#         subtotal = 0
#         for i in ordered_products:
#             subtotal += i.product_price * i.quantity

#         payment = Payment.objects.get(payment_id=transID)

#         context = {
#             'order': order,
#             'ordered_products': ordered_products,
#             'order_number': order.order_number,
#             'transID': payment.payment_id,
#             'payment': payment,
#             'subtotal': subtotal,
#         }
#         return render(request, 'orders/order_complete.html', context)
#     except (Payment.DoesNotExist, Order.DoesNotExist):
#         return redirect('home')









from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status
from carts.models import CartItem
from .models import Order, Payment, OrderProduct
from store.models import Product
from .forms import OrderForm
import datetime
from delivery.models import Rider, Delivery

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def payments(request):
    """
    Complete a payment and move cart items to order products
    """
    body = request.data
    user = request.user

    try:
        order = Order.objects.get(user=user, is_ordered=False, order_number=body['orderID'])
    except Order.DoesNotExist:
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

    # Save payment info
    payment = Payment.objects.create(
        user=user,
        payment_id=body['transID'],
        payment_method=body['payment_method'],
        amount_paid=order.order_total,
        status=body['status'],
    )

    order.payment = payment
    order.is_ordered = True
    order.save()

    # Move cart items to order products
    cart_items = CartItem.objects.filter(user=user)
    for item in cart_items:
        order_product = OrderProduct.objects.create(
            order=order,
            payment=payment,
            user=user,
            product=item.product,
            quantity=item.quantity,
            product_price=item.product.price,
            ordered=True
        )
        order_product.variations.set(item.variations.all())
        order_product.save()

        # Reduce product stock
        product = Product.objects.get(id=item.product.id)
        product.stock -= item.quantity
        product.save()

    # Clear cart
    cart_items.delete()

    return Response({
        "order_number": order.order_number,
        "transID": payment.payment_id
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def place_order(request):
    """
    Place an order from cart items
    """
    user = request.user
    cart_items = CartItem.objects.filter(user=user)
    if not cart_items.exists():
        return Response({"error": "Cart is empty"}, status=status.HTTP_400_BAD_REQUEST)

    total = sum([item.product.price * item.quantity for item in cart_items])
    tax = (2 * total) / 100
    grand_total = total + tax

    # Use serializer-like behavior for form data
    data = request.data
    required_fields = ['first_name', 'last_name', 'phone', 'email', 'address_line_1', 'country', 'state', 'city']
    if not all(field in data for field in required_fields):
        return Response({"error": "Missing required fields"}, status=status.HTTP_400_BAD_REQUEST)

    order = Order.objects.create(
        user=user,
        first_name=data['first_name'],
        last_name=data['last_name'],
        phone=data['phone'],
        email=data['email'],
        address_line_1=data['address_line_1'],
        address_line_2=data.get('address_line_2', ''),
        country=data['country'],
        state=data['state'],
        city=data['city'],
        order_note=data.get('order_note', ''),
        order_total=grand_total,
        tax=tax,
        ip=request.META.get('REMOTE_ADDR')
    )

    # Generate order number
    current_date = datetime.date.today().strftime("%Y%m%d")
    order_number = current_date + str(order.id)
    order.order_number = order_number
    order.save()

    return Response({
        "order_number": order.order_number,
        "total": grand_total,
        "tax": tax
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def order_complete(request):
    """
    Return order details after completion
    """
    order_number = request.query_params.get('order_number')
    transID = request.query_params.get('payment_id')
    user = request.user

    try:
        order = Order.objects.get(order_number=order_number, is_ordered=True, user=user)
    except Order.DoesNotExist:
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

    try:
        payment = Payment.objects.get(payment_id=transID, user=user)
    except Payment.DoesNotExist:
        return Response({"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)

    ordered_products = OrderProduct.objects.filter(order=order)

    subtotal = sum([item.product_price * item.quantity for item in ordered_products])

    from .serializers import OrderSerializer
    serializer = OrderSerializer(order)

    return Response({
        "order": serializer.data,
        "subtotal": subtotal
    })


def create_order(request):
    # your existing order creation logic
    order = Order.objects.create(...)  # example

    # Assign rider automatically
    available_rider = Rider.objects.filter(is_available=True).first()
    if available_rider:
        Delivery.objects.create(order=order, rider=available_rider, status="assigned")
        available_rider.is_available = False
        available_rider.save()
    else:
        Delivery.objects.create(order=order, status="assigned")  # no rider yet

    return JsonResponse({"message": "Order placed successfully"})

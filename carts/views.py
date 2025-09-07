# from django.shortcuts import render, redirect, get_object_or_404
# from store.models import Product, Variation
# from .models import Cart, CartItem
# from django.core.exceptions import ObjectDoesNotExist
# from django.contrib.auth.decorators import login_required

# # Create your views here.
# from django.http import HttpResponse

# def _cart_id(request):
#     cart = request.session.session_key
#     if not cart:
#         cart = request.session.create()
#     return cart

# def add_cart(request, product_id):
#     current_user = request.user
#     product = Product.objects.get(id=product_id) #get the product
#     # If the user is authenticated
#     if current_user.is_authenticated:
#         product_variation = []
#         if request.method == 'POST':
#             for item in request.POST:
#                 key = item
#                 value = request.POST[key]

#                 try:
#                     variation = Variation.objects.get(product=product, variation_category__iexact=key, variation_value__iexact=value)
#                     product_variation.append(variation)
#                 except:
#                     pass


#         is_cart_item_exists = CartItem.objects.filter(product=product, user=current_user).exists()
#         if is_cart_item_exists:
#             cart_item = CartItem.objects.filter(product=product, user=current_user)
#             ex_var_list = []
#             id = []
#             for item in cart_item:
#                 existing_variation = item.variations.all()
#                 ex_var_list.append(list(existing_variation))
#                 id.append(item.id)

#             if product_variation in ex_var_list:
#                 # increase the cart item quantity
#                 index = ex_var_list.index(product_variation)
#                 item_id = id[index]
#                 item = CartItem.objects.get(product=product, id=item_id)
#                 item.quantity += 1
#                 item.save()

#             else:
#                 item = CartItem.objects.create(product=product, quantity=1, user=current_user)
#                 if len(product_variation) > 0:
#                     item.variations.clear()
#                     item.variations.add(*product_variation)
#                 item.save()
#         else:
#             cart_item = CartItem.objects.create(
#                 product = product,
#                 quantity = 1,
#                 user = current_user,
#             )
#             if len(product_variation) > 0:
#                 cart_item.variations.clear()
#                 cart_item.variations.add(*product_variation)
#             cart_item.save()
#         return redirect('cart')
#     # If the user is not authenticated
#     else:
#         product_variation = []
#         if request.method == 'POST':
#             for item in request.POST:
#                 key = item
#                 value = request.POST[key]

#                 try:
#                     variation = Variation.objects.get(product=product, variation_category__iexact=key, variation_value__iexact=value)
#                     product_variation.append(variation)
#                 except:
#                     pass


#         try:
#             cart = Cart.objects.get(cart_id=_cart_id(request)) # get the cart using the cart_id present in the session
#         except Cart.DoesNotExist:
#             cart = Cart.objects.create(
#                 cart_id = _cart_id(request)
#             )
#         cart.save()

#         is_cart_item_exists = CartItem.objects.filter(product=product, cart=cart).exists()
#         if is_cart_item_exists:
#             cart_item = CartItem.objects.filter(product=product, cart=cart)
#             # existing_variations -> database
#             # current variation -> product_variation
#             # item_id -> database
#             ex_var_list = []
#             id = []
#             for item in cart_item:
#                 existing_variation = item.variations.all()
#                 ex_var_list.append(list(existing_variation))
#                 id.append(item.id)

#             print(ex_var_list)

#             if product_variation in ex_var_list:
#                 # increase the cart item quantity
#                 index = ex_var_list.index(product_variation)
#                 item_id = id[index]
#                 item = CartItem.objects.get(product=product, id=item_id)
#                 item.quantity += 1
#                 item.save()

#             else:
#                 item = CartItem.objects.create(product=product, quantity=1, cart=cart)
#                 if len(product_variation) > 0:
#                     item.variations.clear()
#                     item.variations.add(*product_variation)
#                 item.save()
#         else:
#             cart_item = CartItem.objects.create(
#                 product = product,
#                 quantity = 1,
#                 cart = cart,
#             )
#             if len(product_variation) > 0:
#                 cart_item.variations.clear()
#                 cart_item.variations.add(*product_variation)
#             cart_item.save()
#         return redirect('cart')


# def remove_cart(request, product_id, cart_item_id):

#     product = get_object_or_404(Product, id=product_id)
#     try:
#         if request.user.is_authenticated:
#             cart_item = CartItem.objects.get(product=product, user=request.user, id=cart_item_id)
#         else:
#             cart = Cart.objects.get(cart_id=_cart_id(request))
#             cart_item = CartItem.objects.get(product=product, cart=cart, id=cart_item_id)
#         if cart_item.quantity > 1:
#             cart_item.quantity -= 1
#             cart_item.save()
#         else:
#             cart_item.delete()
#     except:
#         pass
#     return redirect('cart')


# def remove_cart_item(request, product_id, cart_item_id):
#     product = get_object_or_404(Product, id=product_id)
#     if request.user.is_authenticated:
#         cart_item = CartItem.objects.get(product=product, user=request.user, id=cart_item_id)
#     else:
#         cart = Cart.objects.get(cart_id=_cart_id(request))
#         cart_item = CartItem.objects.get(product=product, cart=cart, id=cart_item_id)
#     cart_item.delete()
#     return redirect('cart')


# def cart(request, total=0, quantity=0, cart_items=None):
#     try:
#         tax = 0
#         grand_total = 0
#         if request.user.is_authenticated:
#             cart_items = CartItem.objects.filter(user=request.user, is_active=True)
#         else:
#             cart = Cart.objects.get(cart_id=_cart_id(request))
#             cart_items = CartItem.objects.filter(cart=cart, is_active=True)
#         for cart_item in cart_items:
#             total += (cart_item.product.price * cart_item.quantity)
#             quantity += cart_item.quantity
#         tax = (2 * total)/100
#         grand_total = total + tax
#     except ObjectDoesNotExist:
#         pass #just ignore

#     context = {
#         'total': total,
#         'quantity': quantity,
#         'cart_items': cart_items,
#         'tax'       : tax,
#         'grand_total': grand_total,
#     }
#     return render(request, 'store/cart.html', context)


# @login_required(login_url='login')
# def checkout(request, total=0, quantity=0, cart_items=None):
#     try:
#         tax = 0
#         grand_total = 0
#         if request.user.is_authenticated:
#             cart_items = CartItem.objects.filter(user=request.user, is_active=True)
#         else:
#             cart = Cart.objects.get(cart_id=_cart_id(request))
#             cart_items = CartItem.objects.filter(cart=cart, is_active=True)
#         for cart_item in cart_items:
#             total += (cart_item.product.price * cart_item.quantity)
#             quantity += cart_item.quantity
#         tax = (2 * total)/100
#         grand_total = total + tax
#     except ObjectDoesNotExist:
#         pass #just ignore

#     context = {
#         'total': total,
#         'quantity': quantity,
#         'cart_items': cart_items,
#         'tax'       : tax,
#         'grand_total': grand_total,
#     }
#     return render(request, 'store/checkout.html', context)













# cart/views.py
import random
import string
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
from store.models import Product
def _cart_id(request):
    cart_id = request.session.get('cart_id')
    if not cart_id:
        cart_id = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
        request.session['cart_id'] = cart_id
    return cart_id
# ✅ Get cart details (for logged-in users or guest)
@api_view(['GET'])
@permission_classes([AllowAny])
def get_cart(request):
    if request.user.is_authenticated:
        cart_items = CartItem.objects.filter(user=request.user)
    else:
        cart, created = Cart.objects.get_or_create(cart_id=_cart_id(request))
        cart_items = CartItem.objects.filter(cart=cart)

    serializer = CartItemSerializer(cart_items, many=True)
    return Response({"items": serializer.data})

 
@api_view(['POST'])
@permission_classes([AllowAny])
def add_to_cart(request):
    product_id = request.data.get("product_id")
    quantity = int(request.data.get("quantity", 1))  # default quantity = 1

    if not product_id:
        return Response({"error": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

    product = get_object_or_404(Product, id=product_id)

    if request.user.is_authenticated:
        # Logged-in user
        cart_item, created = CartItem.objects.get_or_create(
            product=product,
            user=request.user,
            defaults={'quantity': quantity}
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
    else:
        # Guest user
        cart, _ = Cart.objects.get_or_create(cart_id=_cart_id(request))
        cart_item, created = CartItem.objects.get_or_create(
            product=product,
            cart=cart,
            defaults={'quantity': quantity}
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()

    return Response({"message": "Product added to cart!"}, status=status.HTTP_201_CREATED)
# ✅ Remove product from cart
@api_view(['POST'])
@permission_classes([AllowAny])
def remove_from_cart(request):
    product_id = request.data.get("product_id")
    product = get_object_or_404(Product, id=product_id)

    if request.user.is_authenticated:
        cart_item = CartItem.objects.filter(product=product, user=request.user).first()
    else:
        cart = get_object_or_404(Cart, cart_id=_cart_id(request))
        cart_item = CartItem.objects.filter(product=product, cart=cart).first()

    if cart_item:
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()

    return Response({"message": "Product removed from cart!"}, status=status.HTTP_200_OK)


# ✅ Clear entire cart
@api_view(['POST'])
@permission_classes([AllowAny])
def clear_cart(request):
    if request.user.is_authenticated:
        CartItem.objects.filter(user=request.user).delete()
    else:
        cart = get_object_or_404(Cart, cart_id=_cart_id(request))
        CartItem.objects.filter(cart=cart).delete()

    return Response({"message": "Cart cleared!"}, status=status.HTTP_200_OK)


# Utility: Get or create a cart
def get_cart(request):
    cart_id = request.session.get("cart_id")
    if not cart_id:
        cart = Cart.objects.create()
        request.session["cart_id"] = cart.cart_id
    else:
        cart = Cart.objects.get(cart_id=cart_id)
    return cart


# ✅ This must exist!
@api_view(['GET'])
@permission_classes([AllowAny])
def cart_detail(request):
    cart = get_cart(request)
    serializer = CartSerializer(cart)
    return Response(serializer.data)



@api_view(['POST'])
@permission_classes([AllowAny])
def update_cart_item(request, cart_item_id):
    """
    Update the quantity of a cart item.
    Expects: { "quantity": 2 }
    """
    try:
        cart_item = CartItem.objects.get(id=cart_item_id)
    except CartItem.DoesNotExist:
        return Response({"error": "Cart item not found"}, status=status.HTTP_404_NOT_FOUND)

    quantity = request.data.get("quantity")
    if quantity is None or int(quantity) < 1:
        return Response({"error": "Invalid quantity"}, status=status.HTTP_400_BAD_REQUEST)

    cart_item.quantity = int(quantity)
    cart_item.save()

    serializer = CartItemSerializer(cart_item)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@permission_classes([AllowAny])
def remove_cart_item(request, cart_item_id):
    """
    Remove a cart item completely from the cart.
    """
    try:
        cart_item = CartItem.objects.get(id=cart_item_id)
        cart_item.delete()
        return Response({"message": "Cart item removed successfully"}, status=status.HTTP_200_OK)
    except CartItem.DoesNotExist:
        return Response({"error": "Cart item not found"}, status=status.HTTP_404_NOT_FOUND)
    

@api_view(['GET'])
@permission_classes([AllowAny])
def checkout(request):
    """
    Checkout view: returns cart summary before payment.
    """
    # Normally you'd identify the cart by user/session
    cart_id = request.query_params.get("cart_id")  
    if not cart_id:
        return Response({"error": "cart_id is required"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        cart = Cart.objects.get(cart_id=cart_id)
    except Cart.DoesNotExist:
        return Response({"error": "Cart not found"}, status=status.HTTP_404_NOT_FOUND)

    serializer = CartSerializer(cart)
    return Response({
        "cart": serializer.data,
        "total": sum(item.product.price * item.quantity for item in cart.cartitem_set.all())
    })
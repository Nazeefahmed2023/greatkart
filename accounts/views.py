# from django.shortcuts import render, redirect, get_object_or_404
# from .forms import RegistrationForm, UserForm, UserProfileForm
# from .models import Account, UserProfile
# from orders.models import Order, OrderProduct
# from django.contrib import messages, auth
# from django.contrib.auth.decorators import login_required
# from django.http import HttpResponse

# # Verification email
# from django.contrib.sites.shortcuts import get_current_site
# from django.template.loader import render_to_string
# from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
# from django.utils.encoding import force_bytes
# from django.contrib.auth.tokens import default_token_generator
# from django.core.mail import EmailMessage

# from carts.views import _cart_id
# from carts.models import Cart, CartItem
# import requests


# def register(request):
#     if request.method == 'POST':
#         form = RegistrationForm(request.POST)
#         if form.is_valid():
#             first_name = form.cleaned_data['first_name']
#             last_name = form.cleaned_data['last_name']
#             phone_number = form.cleaned_data['phone_number']
#             email = form.cleaned_data['email']
#             password = form.cleaned_data['password']
#             username = email.split("@")[0]
#             user = Account.objects.create_user(first_name=first_name, last_name=last_name, email=email, username=username, password=password)
#             user.phone_number = phone_number
#             user.save()

#             # Create a user profile
#             profile = UserProfile()
#             profile.user_id = user.id
#             profile.profile_picture = 'default/default-user.png'
#             profile.save()

#             # USER ACTIVATION
#             current_site = get_current_site(request)
#             mail_subject = 'Please activate your account'
#             message = render_to_string('accounts/account_verification_email.html', {
#                 'user': user,
#                 'domain': current_site,
#                 'uid': urlsafe_base64_encode(force_bytes(user.pk)),
#                 'token': default_token_generator.make_token(user),
#             })
#             to_email = email
#             send_email = EmailMessage(mail_subject, message, to=[to_email])
#             send_email.send()
#             # messages.success(request, 'Thank you for registering with us. We have sent you a verification email to your email address [rathan.kumar@gmail.com]. Please verify it.')
#             return redirect('/accounts/login/?command=verification&email='+email)
#     else:
#         form = RegistrationForm()
#     context = {
#         'form': form,
#     }
#     return render(request, 'accounts/register.html', context)


# def login(request):
#     if request.method == 'POST':
#         email = request.POST['email']
#         password = request.POST['password']

#         user = auth.authenticate(email=email, password=password)

#         if user is not None:
#             try:
#                 cart = Cart.objects.get(cart_id=_cart_id(request))
#                 is_cart_item_exists = CartItem.objects.filter(cart=cart).exists()
#                 if is_cart_item_exists:
#                     cart_item = CartItem.objects.filter(cart=cart)

#                     # Getting the product variations by cart id
#                     product_variation = []
#                     for item in cart_item:
#                         variation = item.variations.all()
#                         product_variation.append(list(variation))

#                     # Get the cart items from the user to access his product variations
#                     cart_item = CartItem.objects.filter(user=user)
#                     ex_var_list = []
#                     id = []
#                     for item in cart_item:
#                         existing_variation = item.variations.all()
#                         ex_var_list.append(list(existing_variation))
#                         id.append(item.id)

#                     # product_variation = [1, 2, 3, 4, 6]
#                     # ex_var_list = [4, 6, 3, 5]

#                     for pr in product_variation:
#                         if pr in ex_var_list:
#                             index = ex_var_list.index(pr)
#                             item_id = id[index]
#                             item = CartItem.objects.get(id=item_id)
#                             item.quantity += 1
#                             item.user = user
#                             item.save()
#                         else:
#                             cart_item = CartItem.objects.filter(cart=cart)
#                             for item in cart_item:
#                                 item.user = user
#                                 item.save()
#             except:
#                 pass
#             auth.login(request, user)
#             messages.success(request, 'You are now logged in.')
#             url = request.META.get('HTTP_REFERER')
#             try:
#                 query = requests.utils.urlparse(url).query
#                 # next=/cart/checkout/
#                 params = dict(x.split('=') for x in query.split('&'))
#                 if 'next' in params:
#                     nextPage = params['next']
#                     return redirect(nextPage)
#             except:
#                 return redirect('dashboard')
#         else:
#             messages.error(request, 'Invalid login credentials')
#             return redirect('login')
#     return render(request, 'accounts/login.html')


# @login_required(login_url = 'login')
# def logout(request):
#     auth.logout(request)
#     messages.success(request, 'You are logged out.')
#     return redirect('login')


# def activate(request, uidb64, token):
#     try:
#         uid = urlsafe_base64_decode(uidb64).decode()
#         user = Account._default_manager.get(pk=uid)
#     except(TypeError, ValueError, OverflowError, Account.DoesNotExist):
#         user = None

#     if user is not None and default_token_generator.check_token(user, token):
#         user.is_active = True
#         user.save()
#         messages.success(request, 'Congratulations! Your account is activated.')
#         return redirect('login')
#     else:
#         messages.error(request, 'Invalid activation link')
#         return redirect('register')


# @login_required(login_url = 'login')
# def dashboard(request):
#     orders = Order.objects.order_by('-created_at').filter(user_id=request.user.id, is_ordered=True)
#     orders_count = orders.count()

#     userprofile = UserProfile.objects.get(user_id=request.user.id)
#     context = {
#         'orders_count': orders_count,
#         'userprofile': userprofile,
#     }
#     return render(request, 'accounts/dashboard.html', context)


# def forgotPassword(request):
#     if request.method == 'POST':
#         email = request.POST['email']
#         if Account.objects.filter(email=email).exists():
#             user = Account.objects.get(email__exact=email)

#             # Reset password email
#             current_site = get_current_site(request)
#             mail_subject = 'Reset Your Password'
#             message = render_to_string('accounts/reset_password_email.html', {
#                 'user': user,
#                 'domain': current_site,
#                 'uid': urlsafe_base64_encode(force_bytes(user.pk)),
#                 'token': default_token_generator.make_token(user),
#             })
#             to_email = email
#             send_email = EmailMessage(mail_subject, message, to=[to_email])
#             send_email.send()

#             messages.success(request, 'Password reset email has been sent to your email address.')
#             return redirect('login')
#         else:
#             messages.error(request, 'Account does not exist!')
#             return redirect('forgotPassword')
#     return render(request, 'accounts/forgotPassword.html')


# def resetpassword_validate(request, uidb64, token):
#     try:
#         uid = urlsafe_base64_decode(uidb64).decode()
#         user = Account._default_manager.get(pk=uid)
#     except(TypeError, ValueError, OverflowError, Account.DoesNotExist):
#         user = None

#     if user is not None and default_token_generator.check_token(user, token):
#         request.session['uid'] = uid
#         messages.success(request, 'Please reset your password')
#         return redirect('resetPassword')
#     else:
#         messages.error(request, 'This link has been expired!')
#         return redirect('login')


# def resetPassword(request):
#     if request.method == 'POST':
#         password = request.POST['password']
#         confirm_password = request.POST['confirm_password']

#         if password == confirm_password:
#             uid = request.session.get('uid')
#             user = Account.objects.get(pk=uid)
#             user.set_password(password)
#             user.save()
#             messages.success(request, 'Password reset successful')
#             return redirect('login')
#         else:
#             messages.error(request, 'Password do not match!')
#             return redirect('resetPassword')
#     else:
#         return render(request, 'accounts/resetPassword.html')


# @login_required(login_url='login')
# def my_orders(request):
#     orders = Order.objects.filter(user=request.user, is_ordered=True).order_by('-created_at')
#     context = {
#         'orders': orders,
#     }
#     return render(request, 'accounts/my_orders.html', context)


# @login_required(login_url='login')
# def edit_profile(request):
#     userprofile = get_object_or_404(UserProfile, user=request.user)
#     if request.method == 'POST':
#         user_form = UserForm(request.POST, instance=request.user)
#         profile_form = UserProfileForm(request.POST, request.FILES, instance=userprofile)
#         if user_form.is_valid() and profile_form.is_valid():
#             user_form.save()
#             profile_form.save()
#             messages.success(request, 'Your profile has been updated.')
#             return redirect('edit_profile')
#     else:
#         user_form = UserForm(instance=request.user)
#         profile_form = UserProfileForm(instance=userprofile)
#     context = {
#         'user_form': user_form,
#         'profile_form': profile_form,
#         'userprofile': userprofile,
#     }
#     return render(request, 'accounts/edit_profile.html', context)


# @login_required(login_url='login')
# def change_password(request):
#     if request.method == 'POST':
#         current_password = request.POST['current_password']
#         new_password = request.POST['new_password']
#         confirm_password = request.POST['confirm_password']

#         user = Account.objects.get(username__exact=request.user.username)

#         if new_password == confirm_password:
#             success = user.check_password(current_password)
#             if success:
#                 user.set_password(new_password)
#                 user.save()
#                 # auth.logout(request)
#                 messages.success(request, 'Password updated successfully.')
#                 return redirect('change_password')
#             else:
#                 messages.error(request, 'Please enter valid current password')
#                 return redirect('change_password')
#         else:
#             messages.error(request, 'Password does not match!')
#             return redirect('change_password')
#     return render(request, 'accounts/change_password.html')


# @login_required(login_url='login')
# def order_detail(request, order_id):
#     order_detail = OrderProduct.objects.filter(order__order_number=order_id)
#     order = Order.objects.get(order_number=order_id)
#     subtotal = 0
#     for i in order_detail:
#         subtotal += i.product_price * i.quantity

#     context = {
#         'order_detail': order_detail,
#         'order': order,
#         'subtotal': subtotal,
#     }
#     return render(request, 'accounts/order_detail.html', context)










from pyexpat.errors import messages
from django.contrib.auth import authenticate, get_user_model
from django.contrib.sites.shortcuts import get_current_site
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import EmailMessage
from django.db import transaction

from django.http import JsonResponse
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.contrib.auth.decorators import login_required


from rest_framework.decorators import api_view, permission_classes, parser_classes,authentication_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Account, UserProfile
from orders.models import Order, OrderProduct
from carts.models import Cart, CartItem

from .serializers import (
    UserSerializer, UserProfileSerializer,

)

User = get_user_model()

# ---------------------------
# Auth helpers
# ---------------------------
def _jwt_pair_for_user(user):
    refresh = RefreshToken.for_user(user)
    return str(refresh), str(refresh.access_token)

# ---------------------------
# REGISTER
# ---------------------------
User = get_user_model()
@api_view(["GET"])
@authentication_classes([])   # no CSRF/session
@permission_classes([])       # open to anyone
def api_activate(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        return Response({"message": "Account activated successfully!"})
    return Response({"error": "Invalid or expired activation link"}, status=400)


# ---------------------------
# REGISTER
# ---------------------------
@api_view(['POST'])
@parser_classes([JSONParser])
@authentication_classes([])   # disable CSRF/session
@permission_classes([])       # open to anyone
def api_register(request):
    data = request.data
    required = ['first_name', 'last_name', 'email', 'password', 'phone_number']
    missing = [f for f in required if not data.get(f)]
    if missing:
        return Response({"error": f"Missing fields: {', '.join(missing)}"}, status=400)

    email = data['email'].strip().lower()
    if User.objects.filter(email=email).exists():
        return Response({"error": "Email already exists"}, status=400)

    username = email.split('@')[0]
    with transaction.atomic():
        user = User.objects.create_user(
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=email,
            username=username,
            password=data['password'],
        )
        user.phone_number = data['phone_number']
        user.is_active = False  # require activation
        user.save()

        UserProfile.objects.create(user=user, profile_picture='default/default-user.png')

        # send email with activation link
        current_site = get_current_site(request)
        mail_subject = 'Please activate your account'
        message = render_to_string('accounts/account_verification_email.html', {
            'user': user,
            'domain': current_site,
            'uid': urlsafe_base64_encode(force_bytes(user.pk)),
            'token': default_token_generator.make_token(user),
        })
        EmailMessage(mail_subject, message, to=[email]).send()

    return Response({"message": "Registered. Check email for activation link."}, status=201)


# ---------------------------
# LOGIN
# ---------------------------

@authentication_classes([])   # no authentication needed
@permission_classes([])  
@api_view(['POST'])
@parser_classes([JSONParser])
@authentication_classes([])   # disable CSRF/session
@permission_classes([])       # open to anyone
def api_login(request):
    email = request.data.get('email', '').lower().strip()
    password = request.data.get('password', '')
    cart_id = request.data.get('cart_id')

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"error": "Invalid credentials"}, status=400)

    if not user.check_password(password):
        return Response({"error": "Invalid credentials"}, status=400)

    if not user.is_active:
        return Response({"error": "Account not activated. Check your email."}, status=403)

    # Optional: merge guest cart
    if cart_id:
        try:
            cart = Cart.objects.get(cart_id=cart_id)
            guest_items = CartItem.objects.filter(cart=cart)
            for gi in guest_items:
                existing = CartItem.objects.filter(user=user, product=gi.product)
                matched = None
                for ex in existing:
                    if list(ex.variations.all()) == list(gi.variations.all()):
                        matched = ex
                        break
                if matched:
                    matched.quantity += gi.quantity
                    matched.save()
                    gi.delete()
                else:
                    gi.user = user
                    gi.cart = None
                    gi.save()
        except Cart.DoesNotExist:
            pass

    refresh, access = _jwt_pair_for_user(user)

    return Response({
        "refresh": refresh,
        "access": access,
        "user": UserSerializer(user).data
    })
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_logout(request):
    try:
        token = RefreshToken(request.data.get("refresh"))
        token.blacklist()
        return Response({"message": "Logged out"})
    except Exception:
        return Response({"error": "Invalid refresh token"}, status=400)

# ---------------------------
# DASHBOARD (orders_count + profile)
# ---------------------------
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_dashboard(request):
    orders_count = Order.objects.filter(user=request.user, is_ordered=True).count()
    profile = UserProfile.objects.get(user=request.user)
    return Response({
        "orders_count": orders_count,
        "userprofile": UserProfileSerializer(profile).data
    })

# ---------------------------
# EDIT PROFILE
# ---------------------------
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def api_edit_profile(request):
    user = request.user
    profile = UserProfile.objects.get(user=user)

    # Update user
    for f in ['first_name', 'last_name', 'phone_number']:
        val = request.data.get(f)
        if val is not None:
            setattr(user, f, val)
    user.save()

    # Update profile
    for f in ['address_line_1', 'address_line_2', 'city', 'state', 'country']:
        val = request.data.get(f)
        if val is not None:
            setattr(profile, f, val)

    if 'profile_picture' in request.FILES:
        profile.profile_picture = request.FILES['profile_picture']
    profile.save()

    return Response({
        "message": "Profile updated",
        "user": UserSerializer(user).data,
        "profile": UserProfileSerializer(profile).data
    })

# ---------------------------
# CHANGE PASSWORD
# ---------------------------
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_change_password(request):
    current_password = request.data.get('current_password')
    new_password = request.data.get('new_password')
    confirm_password = request.data.get('confirm_password')

    if not (current_password and new_password and confirm_password):
        return Response({"error": "All fields are required"}, status=400)
    if new_password != confirm_password:
        return Response({"error": "New password and confirm password do not match"}, status=400)
    if not request.user.check_password(current_password):
        return Response({"error": "Current password is incorrect"}, status=400)

    request.user.set_password(new_password)
    request.user.save()
    return Response({"message": "Password updated"})

# ---------------------------
# FORGOT PASSWORD (send email)
# ---------------------------
@api_view(['POST'])
@parser_classes([JSONParser])
def api_forgot_password(request):
    email = request.data.get('email', '').lower().strip()
    if not email:
        return Response({"error": "Email is required"}, status=400)

    if User.objects.filter(email=email).exists():
        user = User.objects.get(email=email)
        current_site = get_current_site(request)
        mail_subject = 'Reset Your Password'
        message = render_to_string('accounts/reset_password_email.html', {
            'user': user,
            'domain': current_site,  # ex: localhost:8000
            'uid': urlsafe_base64_encode(force_bytes(user.pk)),
            'token': default_token_generator.make_token(user),
        })
        EmailMessage(mail_subject, message, to=[email]).send()
        return Response({"message": "Password reset email sent"}, status=200)
    else:
        # Don’t leak whether email exists (optional security)
        return Response({"message": "If the email exists, a reset link was sent"}, status=200)

# ------------------



def resetpassword_validate(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        return JsonResponse({'message': 'Token is valid', 'uid': uid})
    else:
        return JsonResponse({'error': 'Invalid or expired link'}, status=400)
    

  

# ✅ React Native Password Reset
def resetPassword(request):
    if request.method == "POST":
        import json
        data = json.loads(request.body.decode("utf-8"))
        uidb64 = data.get("uidb64")
        token = data.get("token")
        new_password = data.get("new_password")

        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return JsonResponse({"error": "Invalid user"}, status=400)

        if default_token_generator.check_token(user, token):
            user.set_password(new_password)
            user.save()
            return JsonResponse({"success": "Password reset successful"})
        else:
            return JsonResponse({"error": "Invalid token"}, status=400)

    return JsonResponse({"error": "POST request required"}, status=400)




@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user, is_ordered=True).order_by('-created_at')

    # Prepare data in JSON format
    orders_data = []
    for order in orders:
        orders_data.append({
            "id": order.id,
            "order_number": order.order_number,
            "total": str(order.order_total),
            "status": order.status,
            "created_at": order.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        })

    return JsonResponse({"orders": orders_data}, safe=False)


@login_required(login_url='login')
def order_detail(request, order_id):
    try:
        order = Order.objects.get(order_number=order_id, user=request.user)  # make sure order belongs to user
        order_detail = OrderProduct.objects.filter(order=order)

        subtotal = 0
        items = []

        for item in order_detail:
            subtotal += item.product_price * item.quantity
            items.append({
                "product": item.product.product_name,   # assuming product model has product_name
                "price": float(item.product_price),
                "quantity": item.quantity,
                "total": float(item.product_price * item.quantity)
            })

        response_data = {
            "order_id": order.order_number,
            "status": order.status,
            "created_at": order.created_at,
            "subtotal": float(subtotal),
            "items": items
        }

        return JsonResponse(response_data, safe=False, status=200)

    except Order.DoesNotExist:
        return JsonResponse({"error": "Order not found"}, status=404)

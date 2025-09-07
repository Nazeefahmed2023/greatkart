from django.urls import path
from . import views


urlpatterns = [
    # path('', views.Cart, name='cart'),
    # path('add_cart/<int:product_id>/', views.add_to_cart, name='add_cart'),
    # path('remove_cart/<int:product_id>/<int:cart_item_id>/', views.remove_from_cart, name='remove_cart'),
    # path('remove_cart_item/<int:product_id>/<int:cart_item_id>/', views.remove_cart_item, name='remove_cart_item'),


   path('', views.Cart, name='cart'),
    path('add_cart/', views.add_to_cart, name='add_cart'),  # no product_id in URL
    path('remove_cart/<int:product_id>/<int:cart_item_id>/', views.remove_from_cart, name='remove_cart'),
    path('remove_cart_item/<int:product_id>/<int:cart_item_id>/', views.remove_cart_item, name='remove_cart_item'),




#     path('', views.cart_detail, name='cart_detail'),
#     path('add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
#     path('update/<int:cart_item_id>/', views.update_cart_item, name='update_cart_item'),
#     path('remove/<int:cart_item_id>/', views.remove_cart_item, name='remove_cart_item'),
#     path('checkout/', views.checkout, name='checkout'),
 ]

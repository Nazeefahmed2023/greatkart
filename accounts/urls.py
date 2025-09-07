from django.urls import path
from . import views


urlpatterns = [
    path('register/', views.api_register, name='register'),
    path('login/', views.api_login, name='login'),
    path('logout/', views.api_logout, name='logout'),
    path('dashboard/', views.api_dashboard, name='dashboard'),
    # path('', views.dashboard, name='dashboard'),

    path("activate/<uidb64>/<token>/", views.api_activate, name="activate"),
    path('forgotPassword/', views.api_forgot_password, name='forgotPassword'),
    path('resetpassword_validate/<uidb64>/<token>/', views.resetpassword_validate, name='resetpassword_validate'),
    path('resetPassword/', views.resetPassword, name='resetPassword'),
    # path('register/', views.register, name='register'),
    path('my_orders/', views.my_orders, name='my_orders'),
    path('edit_profile/', views.api_edit_profile, name='edit_profile'),
    path('change_password/', views.api_change_password, name='change_password'),
    path('order_detail/<int:order_id>/', views.order_detail, name='order_detail'),


]

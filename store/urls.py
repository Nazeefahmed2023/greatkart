from django.urls import path
from . import views

from django.urls import path
from . import views

urlpatterns = [
    # path('', views.store, name='store'),
    # path('category/<slug:category_slug>/', views.store, name='products_by_category'),
    # path('category/<slug:category_slug>/<slug:product_slug>/', views.product_detail, name='product_detail'),
    # path('search/', views.search, name='search'),
    # path('submit_review/<int:product_id>/', views.submit_review, name='submit_review'),




    path('', views.store_api, name='store'),
    path('products/', views.product_list, name='product_list'),
    path('products/<slug:category_slug>/<slug:product_slug>/', views.product_detail, name='product_detail'),
    path('search/', views.product_search, name='product_search'),
    path('submit_review/<int:product_id>/', views.submit_review, name='submit_review'),
]



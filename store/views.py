# from django.shortcuts import render, get_object_or_404, redirect
# from .models import Product, ReviewRating, ProductGallery
# from category.models import Category
# from carts.models import CartItem
# from django.db.models import Q

# from carts.views import _cart_id
# from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
# from django.http import HttpResponse
# from .forms import ReviewForm
# from django.contrib import messages
# from orders.models import OrderProduct


# def store(request, category_slug=None):
#     categories = None
#     products = None

#     if category_slug != None:
#         categories = get_object_or_404(Category, slug=category_slug)
#         products = Product.objects.filter(category=categories, is_available=True)
#         paginator = Paginator(products, 1)
#         page = request.GET.get('page')
#         paged_products = paginator.get_page(page)
#         product_count = products.count()
#     else:
#         products = Product.objects.all().filter(is_available=True).order_by('id')
#         paginator = Paginator(products, 3)
#         page = request.GET.get('page')
#         paged_products = paginator.get_page(page)
#         product_count = products.count()

#     context = {
#         'products': paged_products,
#         'product_count': product_count,
#     }
#     return render(request, 'store/store.html', context)


# def product_detail(request, category_slug, product_slug):
#     try:
#         single_product = Product.objects.get(category__slug=category_slug, slug=product_slug)
#         in_cart = CartItem.objects.filter(cart__cart_id=_cart_id(request), product=single_product).exists()
#     except Exception as e:
#         raise e

#     if request.user.is_authenticated:
#         try:
#             orderproduct = OrderProduct.objects.filter(user=request.user, product_id=single_product.id).exists()
#         except OrderProduct.DoesNotExist:
#             orderproduct = None
#     else:
#         orderproduct = None

#     # Get the reviews
#     reviews = ReviewRating.objects.filter(product_id=single_product.id, status=True)

#     # Get the product gallery
#     product_gallery = ProductGallery.objects.filter(product_id=single_product.id)

#     context = {
#         'single_product': single_product,
#         'in_cart'       : in_cart,
#         'orderproduct': orderproduct,
#         'reviews': reviews,
#         'product_gallery': product_gallery,
#     }
#     return render(request, 'store/product_detail.html', context)


# def search(request):
#     if 'keyword' in request.GET:
#         keyword = request.GET['keyword']
#         if keyword:
#             products = Product.objects.order_by('-created_date').filter(Q(description__icontains=keyword) | Q(product_name__icontains=keyword))
#             product_count = products.count()
#     context = {
#         'products': products,
#         'product_count': product_count,
#     }
#     return render(request, 'store/store.html', context)


# def submit_review(request, product_id):
#     url = request.META.get('HTTP_REFERER')
#     if request.method == 'POST':
#         try:
#             reviews = ReviewRating.objects.get(user__id=request.user.id, product__id=product_id)
#             form = ReviewForm(request.POST, instance=reviews)
#             form.save()
#             messages.success(request, 'Thank you! Your review has been updated.')
#             return redirect(url)
#         except ReviewRating.DoesNotExist:
#             form = ReviewForm(request.POST)
#             if form.is_valid():
#                 data = ReviewRating()
#                 data.subject = form.cleaned_data['subject']
#                 data.rating = form.cleaned_data['rating']
#                 data.review = form.cleaned_data['review']
#                 data.ip = request.META.get('REMOTE_ADDR')
#                 data.product_id = product_id
#                 data.user_id = request.user.id
#                 data.save()
#                 messages.success(request, 'Thank you! Your review has been submitted.')
#                 return redirect(url)

















from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Q

from .models import Product, ReviewRating
from .serializers import ProductSerializer, ReviewRatingSerializer

# ✅ API to list all products (with optional pagination and category filter)
@api_view(['GET'])
@permission_classes([AllowAny])
def product_list(request):
    category_slug = request.query_params.get('category')
    page = int(request.query_params.get('page', 1))
    page_size = int(request.query_params.get('page_size', 10))

    products = Product.objects.filter(is_available=True)

    if category_slug:
        products = products.filter(category__slug=category_slug)

    total = products.count()
    start = (page - 1) * page_size
    end = start + page_size
    serializer = ProductSerializer(products[start:end], many=True)

    return Response({
        "total": total,
        "page": page,
        "page_size": page_size,
        "products": serializer.data
    })


# ✅ API for product detail
@api_view(['GET'])
@permission_classes([AllowAny])
def product_detail(request, category_slug, product_slug):
    try:
        product = Product.objects.get(category__slug=category_slug, slug=product_slug)
    except Product.DoesNotExist:
        return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

    serializer = ProductSerializer(product)
    return Response(serializer.data)


# ✅ API for product search
@api_view(['GET'])
@permission_classes([AllowAny])
def product_search(request):
    keyword = request.query_params.get('keyword', '')

    if keyword:
        products = Product.objects.filter(
            Q(description__icontains=keyword) | Q(product_name__icontains=keyword),
            is_available=True
        )
    else:
        products = Product.objects.none()

    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


# ✅ API for submitting/updating reviews
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_review(request, product_id):
    user = request.user
    data = request.data

    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

    try:
        # If review exists, update it
        review = ReviewRating.objects.get(user=user, product=product)
        review.subject = data.get("subject", review.subject)
        review.review = data.get("review", review.review)
        review.rating = data.get("rating", review.rating)
        review.save()
        serializer = ReviewRatingSerializer(review)
        return Response({"message": "Review updated", "review": serializer.data})
    except ReviewRating.DoesNotExist:
        # Otherwise, create new review
        review = ReviewRating.objects.create(
            user=user,
            product=product,
            subject=data.get("subject", ""),
            review=data.get("review", ""),
            rating=data.get("rating", 5),
            ip=request.META.get('REMOTE_ADDR'),
        )
        serializer = ReviewRatingSerializer(review)
        return Response({"message": "Review created", "review": serializer.data}, status=status.HTTP_201_CREATED)

def store_api(request, category_slug=None):
    if category_slug:
        category = get_object_or_404(category, slug=category_slug)
        products = Product.objects.filter(category=category, is_available=True)
        paginator = paginator(products, 1)
    else:
        products = Product.objects.filter(is_available=True).order_by('id')
        paginator = paginator(products, 3)

    page = request.GET.get('page')
    paged_products = paginator.get_page(page)
    product_count = products.count()

    # Convert queryset into list of dictionaries
    product_list = []
    for product in paged_products:
        product_list.append({
            "id": product.id,
            "name": product.product_name,
            "price": float(product.price),
            "description": product.description,
            "image": product.images.url if product.images else None
        })

    return JsonResponse({
        "products": product_list,
        "product_count": product_count,
        "current_page": paged_products.number,
        "total_pages": paginator.num_pages,
    })




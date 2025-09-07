from rest_framework import serializers
from .models import Product, ReviewRating, ProductGallery

# Serializer for Product Gallery Images
class ProductGallerySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductGallery
        fields = ['id', 'image']


# Serializer for Reviews
class ReviewRatingSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)  # show username instead of ID

    class Meta:
        model = ReviewRating
        fields = ['id', 'user', 'subject', 'review', 'rating', 'status', 'created_at']


# Serializer for Products
class ProductSerializer(serializers.ModelSerializer):
    gallery = ProductGallerySerializer(many=True, read_only=True, source='productgallery_set')
    reviews = ReviewRatingSerializer(many=True, read_only=True, source='reviewrating_set')

    class Meta:
        model = Product
        fields = [
            'id',
            'product_name',
            'slug',
            'description',
            'price',
            'images',
            'stock',
            'is_available',
            'category',
            'created_date',
            'modified_date',
            'gallery',
            'reviews'
        ]

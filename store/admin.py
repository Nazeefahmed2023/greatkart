from django.contrib import admin
from .models import Product, Variation, ReviewRating, ProductGallery

# Inline for ProductGallery
class ProductGalleryInline(admin.TabularInline):
    model = ProductGallery
    extra = 1
    # If you want, you can show the image in admin using readonly_fields
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return f'<img src="{obj.image.url}" style="height: 50px;" />'
        return ""
    image_preview.allow_tags = True
    image_preview.short_description = 'Preview'

# Admin for Product
class ProductAdmin(admin.ModelAdmin):
    list_display = ('product_name', 'price', 'stock', 'category', 'modified_date', 'is_available')
    prepopulated_fields = {'slug': ('product_name',)}
    inlines = [ProductGalleryInline]

# Admin for Variation
class VariationAdmin(admin.ModelAdmin):
    list_display = ('product', 'variation_category', 'variation_value', 'is_active')
    list_editable = ('is_active',)
    list_filter = ('product', 'variation_category', 'variation_value')

# Register models
admin.site.register(Product, ProductAdmin)
admin.site.register(Variation, VariationAdmin)
admin.site.register(ReviewRating)
admin.site.register(ProductGallery)

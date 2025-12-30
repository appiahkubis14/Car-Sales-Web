from django.contrib import admin
from .models import *

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active', 'display_order']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_active', 'display_order']

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ['title', 'make', 'model', 'year', 'price', 'is_active', 'is_featured']
    list_filter = ['status', 'fuel_type', 'transmission', 'is_active', 'is_featured']
    search_fields = ['title', 'make', 'model', 'description']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['views', 'wishlist_count', 'created_at', 'updated_at']

@admin.register(CarImage)
class CarImageAdmin(admin.ModelAdmin):
    list_display = ['car', 'is_primary', 'display_order']
    list_editable = ['is_primary', 'display_order']

# Register other models similarly...
admin.site.register(Dealer)
admin.site.register(Wishlist)
admin.site.register(Inquiry)
admin.site.register(TestDrive)
admin.site.register(FeaturedCar)
admin.site.register(Review)
admin.site.register(ContactMessage)
admin.site.register(SiteConfiguration)
admin.site.register(NewsletterSubscriber)
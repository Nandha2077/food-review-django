from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, PG, Restaurant, Review, PGImage, RestaurantImage


# ---------------------------------------------------
# CUSTOM USER ADMIN
# ---------------------------------------------------
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ("username", "fullname", "batch_number", "email", "is_staff")
    fieldsets = UserAdmin.fieldsets + (
        ("Additional Info", {"fields": ("fullname", "batch_number")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Additional Info", {"fields": ("fullname", "batch_number")}),
    )


# ---------------------------------------------------
# PG IMAGE INLINE
# ---------------------------------------------------
class PGImageInline(admin.TabularInline):
    model = PGImage
    extra = 1


# ---------------------------------------------------
# PG ADMIN
# ---------------------------------------------------
class PGAdmin(admin.ModelAdmin):
    list_display = ("name", "pg_type", "location", "price", "rating")
    list_filter = ("pg_type", "location")
    search_fields = ("name", "location")
    inlines = [PGImageInline]  # Add images inline


# ---------------------------------------------------
# RESTAURANT IMAGE INLINE
# ---------------------------------------------------
class RestaurantImageInline(admin.TabularInline):
    model = RestaurantImage
    extra = 1


# ---------------------------------------------------
# RESTAURANT ADMIN
# ---------------------------------------------------
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "rating")
    search_fields = ("name", "location")
    list_filter = ("location",)
    inlines = [RestaurantImageInline]  # Add images inline


# ---------------------------------------------------
# REVIEW ADMIN
# ---------------------------------------------------
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("user", "rating", "pg", "restaurant", "date")
    list_filter = ("rating", "date")
    search_fields = ("user__username", "pg__name", "restaurant__name")


# ---------------------------------------------------
# REGISTER MODELS
# ---------------------------------------------------
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(PG, PGAdmin)
admin.site.register(Restaurant, RestaurantAdmin)
admin.site.register(Review, ReviewAdmin)

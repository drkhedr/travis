from django.contrib import admin
from .models import Destination, TravelPackage, PackageImage, PriceOption, Review, Booking


class PackageImageInline(admin.TabularInline):
    model = PackageImage
    extra = 1
    fields = ["image", "alt_text", "is_featured"]


class PriceOptionInline(admin.TabularInline):
    model = PriceOption
    extra = 1
    fields = ["hotel_rating", "price", "discount_price"]


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active", "created_at"]
    list_filter = ["is_active", "created_at"]
    search_fields = ["name", "description"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        ("Basic Information", {"fields": ("name", "description")}),
        ("Image", {"fields": ("image", "alt_text")}),
        ("Visibility", {"fields": ("is_active",)}),
        ("Metadata", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(TravelPackage)
class TravelPackageAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "get_destinations_display",
        "duration",
        "start_date",
        "end_date",
        "last_application",
        "is_active",
        "is_featured",
        "get_starting_price",
        "created_at",
    ]
    list_filter = ["destinations", "duration", "is_active", "is_featured", "last_application", "created_at"]
    search_fields = ["title", "destinations__name", "description"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        ("Basic Information", {"fields": ("title", "destinations", "duration", "start_date", "end_date", "last_application")}),
        ("Visibility", {"fields": ("is_active", "is_featured")}),
        ("Content", {"fields": ("description", "highlights")}),
        ("Metadata", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )
    inlines = [PackageImageInline, PriceOptionInline]

    def get_destinations_display(self, obj):
        """Display destinations as comma-separated list"""
        return ", ".join([d.name for d in obj.destinations.all()])

    get_destinations_display.short_description = "Destinations"


@admin.register(PackageImage)
class PackageImageAdmin(admin.ModelAdmin):
    list_display = ["package", "alt_text", "is_featured", "created_at"]
    list_filter = ["package", "is_featured", "created_at"]
    search_fields = ["package__title", "alt_text"]
    readonly_fields = ["created_at"]


@admin.register(PriceOption)
class PriceOptionAdmin(admin.ModelAdmin):
    list_display = ["package", "hotel_rating", "price", "discount_price", "get_discount_percentage"]
    list_filter = ["package", "hotel_rating"]
    search_fields = ["package__title"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        ("Package & Hotel", {"fields": ("package", "hotel_rating")}),
        ("Pricing", {"fields": ("price", "discount_price")}),
        ("Details", {"fields": ("inclusions",)}),
        ("Metadata", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["package", "user", "score", "created_at"]
    list_filter = ["score", "created_at", "package"]
    search_fields = ["package__title", "user__username", "user__email", "comment"]
    readonly_fields = ["created_at"]


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["id", "full_name", "package", "num_travelers", "total_cost", "status", "created_at"]
    list_filter = ["package", "status", "created_at", "user"]
    search_fields = ["full_name", "email", "phone", "package__title", "user__username"]
    readonly_fields = ["created_at", "updated_at", "user", "package", "price_option"]
    fieldsets = (
        ("Booking Information", {"fields": ("user", "package", "price_option")}),
        ("Guest Details", {"fields": ("full_name", "email", "phone")}),
        ("Booking Details", {"fields": ("num_travelers", "total_cost", "notes")}),
        ("Status & Notes", {"fields": ("status", "admin_note")}),
        ("Metadata", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Destination(models.Model):
    """Model for travel destinations"""

    name = models.CharField(max_length=200, unique=True, help_text="Destination name")
    description = models.TextField(help_text="Description of the destination")
    image = models.ImageField(upload_to="media/destinations/%Y/%m/", help_text="Destination image")
    alt_text = models.CharField(max_length=200, help_text="Alternative text for image")
    is_active = models.BooleanField(default=True, help_text="Controls whether the destination is visible")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_active_packages(self):
        """Get all active packages for this destination"""
        return self.travel_packages.filter(is_active=True)


class TravelPackage(models.Model):
    """Model for travel packages/tours"""

    title = models.CharField(max_length=200, help_text="Package name")
    destinations = models.ManyToManyField(Destination, related_name="travel_packages", help_text="Travel destinations")
    description = models.TextField(help_text="Detailed description of the package")
    duration = models.IntegerField(help_text="Number of days for the package")
    highlights = models.TextField(blank=True, help_text="Key highlights (one per line)")
    start_date = models.DateField(null=True, blank=True, help_text="Package start date")
    end_date = models.DateField(null=True, blank=True, help_text="Package end date")
    last_application = models.DateField(null=True, blank=True, help_text="Last date to apply")
    is_active = models.BooleanField(default=True, help_text="Controls whether the package is visible")
    is_featured = models.BooleanField(default=False, help_text="Show this package on the home page")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.duration} days)"

    def get_featured_image(self):
        """Get the featured image for this package"""
        return self.images.filter(is_featured=True).first()

    def get_starting_price(self):
        """Get the lowest price option"""
        price_option = self.price_options.order_by("price").first()
        return price_option.price if price_option else None


class PackageImage(models.Model):
    """Model for package images"""

    package = models.ForeignKey(TravelPackage, on_delete=models.CASCADE, related_name="images", help_text="Associated travel package")
    image = models.ImageField(upload_to="media/packages/%Y/%m/", help_text="Package image")
    alt_text = models.CharField(max_length=200, help_text="Alternative text for accessibility")
    is_featured = models.BooleanField(default=False, help_text="Mark as featured image for the package")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_featured", "-created_at"]

    def __str__(self):
        return f"{self.package.title} - Image"


class PriceOption(models.Model):
    """Model for price options based on hotel rating"""

    HOTEL_RATINGS = (
        ("3_star", "3-Star Hotel"),
        ("4_star", "4-Star Hotel"),
        ("5_star", "5-Star Hotel"),
        ("luxury", "Luxury Resort"),
    )

    package = models.ForeignKey(TravelPackage, on_delete=models.CASCADE, related_name="price_options", help_text="Associated travel package")
    hotel_rating = models.CharField(max_length=20, choices=HOTEL_RATINGS, help_text="Hotel rating category")
    price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Base price per person")
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Discounted price (optional)")
    inclusions = models.TextField(blank=True, help_text="What's included (one per line)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["price"]
        unique_together = ("package", "hotel_rating")
        verbose_name_plural = "Price Options"

    def __str__(self):
        return f"{self.package.title} - {self.get_hotel_rating_display()}: L.E.{self.price}"

    def get_discount_percentage(self):
        """Calculate discount percentage if available"""
        if self.discount_price and self.price:
            discount = ((self.price - self.discount_price) / self.price) * 100
            return round(discount, 1)
        return None


class Review(models.Model):
    package = models.ForeignKey(TravelPackage, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="package_reviews")
    score = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.package.title} - {self.user.username}: {self.score}"


class Booking(models.Model):
    """Model for tour package bookings"""

    STATUS_CHOICES = (
        ("received", "Received"),
        ("processing", "Processing"),
        ("accepted", "Accepted"),
        ("completed", "Completed"),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings")
    package = models.ForeignKey(TravelPackage, on_delete=models.CASCADE, related_name="bookings")
    price_option = models.ForeignKey(PriceOption, on_delete=models.SET_NULL, null=True)
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    num_travelers = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    total_cost = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="received")
    admin_note = models.TextField(blank=True, help_text="Internal notes for admin")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Booking {self.id} - {self.package.title} by {self.full_name}"

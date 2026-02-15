from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from decimal import Decimal
from .forms import ReviewForm
from .models import TravelPackage, PriceOption, Booking, Destination


def package_list(request):
    """View to list all tour packages with pagination"""
    packages = TravelPackage.objects.filter(is_active=True)

    # Pagination - 9 packages per page
    paginator = Paginator(packages, 9)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "packages": page_obj.object_list,
    }
    return render(request, "plans/package_list.html", context)


def destination_packages(request, destination_id):
    """View to list all packages for a specific destination"""
    destination = get_object_or_404(Destination, pk=destination_id, is_active=True)
    packages = destination.travel_packages.filter(is_active=True).prefetch_related("images", "price_options")

    # Pagination - 9 packages per page
    paginator = Paginator(packages, 9)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "destination": destination,
        "page_obj": page_obj,
        "packages": page_obj.object_list,
    }
    return render(request, "plans/destination_packages.html", context)


def package_detail(request, pk):
    """View to show details of a specific tour package"""
    package = get_object_or_404(TravelPackage, pk=pk, is_active=True)
    reviews = package.reviews.select_related("user").all()

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"/accounts/login/?next=/packages/{package.id}/")
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.package = package
            review.user = request.user
            review.save()
            messages.success(request, "Thanks for your review!")
            return redirect("package_detail", pk=package.id)
    else:
        form = ReviewForm()

    form.fields["score"].widget.attrs.update({"class": "select select-bordered w-full"})
    form.fields["comment"].widget.attrs.update({"class": "textarea textarea-bordered w-full"})

    context = {
        "package": package,
        "featured_image": package.get_featured_image(),
        "all_images": package.images.all(),
        "price_options": package.price_options.all(),
        "reviews": reviews,
        "review_form": form,
    }
    return render(request, "plans/package_detail.html", context)


@login_required
def package_booking(request, pk):
    package = get_object_or_404(TravelPackage, pk=pk, is_active=True)
    profile = getattr(request.user, "profile", None)

    if profile is None:
        from users.models import Profile

        profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        # Get form data
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        hotel_rating_id = request.POST.get("hotel_rating")
        num_travelers = int(request.POST.get("num_travelers", 1))
        notes = request.POST.get("notes", "").strip()

        # Validate required fields
        if not all([full_name, email, phone, hotel_rating_id]):
            messages.error(request, "Please fill in all required fields.")
            return redirect("package_booking", pk=pk)

        try:
            price_option = PriceOption.objects.get(id=hotel_rating_id, package=package)
        except PriceOption.DoesNotExist:
            messages.error(request, "Invalid hotel option selected.")
            return redirect("package_booking", pk=pk)

        # Calculate total cost
        unit_price = price_option.discount_price or price_option.price
        total_cost = Decimal(str(unit_price)) * num_travelers

        # Create booking
        booking = Booking.objects.create(
            user=request.user,
            package=package,
            price_option=price_option,
            full_name=full_name,
            email=email,
            phone=phone,
            num_travelers=num_travelers,
            total_cost=total_cost,
            notes=notes,
        )

        messages.success(request, "Booking request submitted successfully!")
        return redirect("booking_success", booking_id=booking.id)

    context = {
        "package": package,
        "featured_image": package.get_featured_image(),
        "profile": profile,
        "price_options": package.price_options.all(),
    }
    return render(request, "plans/package_booking.html", context)


@login_required
def booking_success(request, booking_id):
    """View to display booking confirmation"""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    context = {
        "booking": booking,
    }
    return render(request, "plans/booking_success.html", context)


@login_required
def my_bookings(request):
    """View to display user's booking history"""
    bookings = Booking.objects.filter(user=request.user).select_related("package", "price_option")

    context = {
        "bookings": bookings,
    }
    return render(request, "plans/my_bookings.html", context)

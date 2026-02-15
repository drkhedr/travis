from datetime import timedelta

from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from plans.models import Destination, TravelPackage

from .forms import ContactMessageForm


def home(request):
    packages = TravelPackage.objects.prefetch_related("images", "price_options").filter(is_active=True, is_featured=True).all()[:3]
    destinations = Destination.objects.filter(is_active=True).all()

    today = timezone.localdate()
    soon_cutoff = today + timedelta(days=7)
    for package in packages:
        package.ends_soon = bool(package.last_application and today <= package.last_application <= soon_cutoff)

    return render(request, "home.html", {"packages": packages, "destinations": destinations})


def contact_submit(request):
    if request.method != "POST":
        return redirect("home")

    form = ContactMessageForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "Thanks for reaching out! We'll get back to you soon.")
    else:
        messages.error(request, "Please check the form and try again.")

    fallback_url = f"{reverse('home')}#contact"
    referrer = request.META.get("HTTP_REFERER")
    if referrer and url_has_allowed_host_and_scheme(referrer, allowed_hosts={request.get_host()}):
        return redirect(referrer)
    return redirect(fallback_url)

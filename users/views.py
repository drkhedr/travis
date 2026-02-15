from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ProfileUpdateForm, SignUpForm, UserUpdateForm
from .models import Profile


def login_view(request):
    next_url = request.GET.get("next") or request.POST.get("next") or "home"

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect(next_url)
    else:
        form = AuthenticationForm(request)

    form.fields["username"].widget.attrs.update({"class": "input input-bordered w-full"})
    form.fields["password"].widget.attrs.update({"class": "input input-bordered w-full"})

    return render(request, "users/login.html", {"form": form, "next": next_url})


def signup_view(request):
    next_url = request.GET.get("next") or request.POST.get("next") or "home"

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect(next_url)
    else:
        form = SignUpForm()

    form.fields["username"].widget.attrs.update({"class": "input input-bordered w-full"})
    form.fields["email"].widget.attrs.update({"class": "input input-bordered w-full"})
    form.fields["first_name"].widget.attrs.update({"class": "input input-bordered w-full"})
    form.fields["last_name"].widget.attrs.update({"class": "input input-bordered w-full"})
    form.fields["phone_number"].widget.attrs.update({"class": "input input-bordered w-full"})
    form.fields["address"].widget.attrs.update({"class": "textarea textarea-bordered w-full"})
    form.fields["password1"].widget.attrs.update({"class": "input input-bordered w-full"})
    form.fields["password2"].widget.attrs.update({"class": "input input-bordered w-full"})

    return render(request, "users/signup.html", {"form": form, "next": next_url})


def logout_view(request):
    logout(request)
    return redirect("home")


@login_required
def account_settings(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Account details updated.")
            return redirect("account_settings")
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    user_form.fields["username"].widget.attrs.update({"class": "input input-bordered w-full"})
    user_form.fields["email"].widget.attrs.update({"class": "input input-bordered w-full"})
    user_form.fields["first_name"].widget.attrs.update({"class": "input input-bordered w-full"})
    user_form.fields["last_name"].widget.attrs.update({"class": "input input-bordered w-full"})
    profile_form.fields["phone_number"].widget.attrs.update({"class": "input input-bordered w-full"})
    profile_form.fields["address"].widget.attrs.update({"class": "textarea textarea-bordered w-full"})

    context = {
        "user_form": user_form,
        "profile_form": profile_form,
    }
    return render(request, "users/account_settings.html", context)


@login_required
def password_change_view(request):
    if request.method == "POST":
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Password updated successfully.")
            return redirect("password_change")
    else:
        form = PasswordChangeForm(user=request.user)

    form.fields["old_password"].widget.attrs.update({"class": "input input-bordered w-full"})
    form.fields["new_password1"].widget.attrs.update({"class": "input input-bordered w-full"})
    form.fields["new_password2"].widget.attrs.update({"class": "input input-bordered w-full"})

    return render(request, "users/password_change.html", {"form": form})

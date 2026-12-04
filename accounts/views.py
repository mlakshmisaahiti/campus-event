from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages

from .forms import SignupForm, ProfileForm
from .models import UserProfile


def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST, request.FILES)

        if form.is_valid():
            user = form.save()

            UserProfile.objects.create(
                user=user,
                profile_image=form.cleaned_data.get('profile_image')
            )

            login(request, user)
            messages.success(request, "Account created successfully!")
            return redirect('workshop_list')
    else:
        form = SignupForm()

    return render(request, 'accounts/signup.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        identifier = request.POST.get('username', '').strip()
        if '@' in identifier:
            from django.contrib.auth.models import User
            try:
                identifier = User.objects.get(email__iexact=identifier).username
            except (User.DoesNotExist, User.MultipleObjectsReturned):
                pass
        form = AuthenticationForm(request, data={
            'username': identifier,
            'password': request.POST.get('password', ''),
        })

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Welcome back!")
            return redirect('workshop_list')
    else:
        form = AuthenticationForm(request)

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def profile_view(request):
    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'accounts/profile.html', {
        'form': form,
        'profile': profile,
    })


@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('workshop_list')

    return redirect('workshop_list')
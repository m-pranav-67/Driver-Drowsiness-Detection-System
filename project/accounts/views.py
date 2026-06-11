from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required

from detection.models import DetectionLog
from .models import Organization, UserProfile


# ---------------------------
# LOGIN
# ---------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            profile, _ = UserProfile.objects.get_or_create(user=user)

            if profile.user_type == 'admin':
                return redirect('admin_dashboard')
            elif profile.user_type == 'driver':
                return redirect('driver_dashboard')
            else:
                return redirect('dashboard')

        return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')


# ---------------------------
# REGISTER CHOICE
# ---------------------------
def register_choice(request):
    return render(request, 'register_choice.html')


# ---------------------------
# ADMIN REGISTER
# ---------------------------
def register_admin(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        org_name = request.POST.get('organization')

        if not username or not password or not org_name:
            return render(request, 'register_admin.html', {'error': 'All fields required'})

        if User.objects.filter(username=username).exists():
            return render(request, 'register_admin.html', {'error': 'Username exists'})

        user = User.objects.create_user(username=username, password=password)

        organization, _ = Organization.objects.get_or_create(name=org_name)

        UserProfile.objects.create(
            user=user,
            user_type='admin',
            organization=organization
        )

        return redirect('login')

    return render(request, 'register_admin.html')


# ---------------------------
# DRIVER REGISTER
# ---------------------------
def register_driver(request):
    orgs = Organization.objects.all()

    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        org_name = request.POST.get('organization')
        shift = request.POST.get('shift')

        if not username or not password or not org_name:
            return render(request, 'register_driver.html', {
                'orgs': orgs,
                'error': 'All fields required'
            })

        if User.objects.filter(username=username).exists():
            return render(request, 'register_driver.html', {
                'orgs': orgs,
                'error': 'Username exists'
            })

        user = User.objects.create_user(username=username, password=password)

        organization = Organization.objects.filter(name=org_name).first()

        if not organization:
            return render(request, 'register_driver.html', {
                'orgs': orgs,
                'error': 'Invalid organization'
            })

        UserProfile.objects.create(
            user=user,
            user_type='driver',
            organization=organization,
            shift=shift
        )

        return redirect('login')

    return render(request, 'register_driver.html', {'orgs': orgs})


# ---------------------------
# NORMAL USER REGISTER
# ---------------------------
def register_user(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not username or not password:
            return render(request, 'register_user.html', {'error': 'All fields required'})

        if User.objects.filter(username=username).exists():
            return render(request, 'register_user.html', {'error': 'Username exists'})

        user = User.objects.create_user(username=username, password=password)

        UserProfile.objects.create(
            user=user,
            user_type='normal'
        )

        return redirect('login')

    return render(request, 'register_user.html')


# ---------------------------
# USER DASHBOARD
# ---------------------------
@login_required
def dashboard(request):
    logs = DetectionLog.objects.filter(
        driver=request.user
    ).order_by('-timestamp')[:5]

    return render(request, 'dashboard.html', {
        'logs': logs
    })


# ---------------------------
# DRIVER DASHBOARD
# ---------------------------
@login_required
def driver_dashboard(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if profile.user_type != 'driver':
        return redirect('dashboard')

    logs = DetectionLog.objects.filter(
        driver=request.user
    ).order_by('-timestamp')

    return render(request, 'driver_dashboard.html', {
        'logs': logs
    })


# ---------------------------
# ADMIN DASHBOARD
# ---------------------------
@login_required
def admin_dashboard(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if profile.user_type != 'admin':
        return redirect('dashboard')

    users = UserProfile.objects.filter(
        organization=profile.organization,
        user_type='driver'
    )

    logs = DetectionLog.objects.filter(
        driver__userprofile__organization=profile.organization
    ).order_by('-timestamp')

    return render(request, 'admin_dashboard.html', {
        'users': users,
        'logs': logs
    })


# ---------------------------
# LOGOUT
# ---------------------------
def logout_view(request):
    logout(request)
    return redirect('login')
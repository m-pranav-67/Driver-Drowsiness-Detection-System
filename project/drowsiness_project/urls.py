from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect


urlpatterns = [
    # ---------------------------
    # ADMIN PANEL
    # ---------------------------
    path('admin/', admin.site.urls),

    # ---------------------------
    # HOME → REDIRECT TO LOGIN
    # ---------------------------
    path('', lambda request: redirect('login'), name='home'),

    # ---------------------------
    # ACCOUNTS (login, dashboard)
    # URL: /login/, /dashboard/
    # ---------------------------
    path('', include('accounts.urls')),

    # ---------------------------
    # DETECTION APP
    # URL: /detection/
    # ---------------------------
    path('detection/', include('detection.urls')),
]
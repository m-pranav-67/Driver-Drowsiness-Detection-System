from django.urls import path
from . import views

urlpatterns = [

    # ---------------------------
    # AUTHENTICATION
    # ---------------------------
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # ---------------------------
    # REGISTRATION FLOW
    # ---------------------------
    path('register/', views.register_choice, name='register'),
    path('register/admin/', views.register_admin, name='register_admin'),
    path('register/driver/', views.register_driver, name='register_driver'),
    path('register/user/', views.register_user, name='register_user'),

    # ---------------------------
    # DASHBOARDS
    # ---------------------------
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('driver-dashboard/', views.driver_dashboard, name='driver_dashboard'),

    # ---------------------------
    # ❌ REMOVE THIS (IMPORTANT)
    # Logs should be handled by detection app
    # ---------------------------
    # path('logs/', views.view_logs, name='view_logs'),
]
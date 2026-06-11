from django.urls import path
from . import views

app_name = 'detection'   # ✅ important (namespacing)

urlpatterns = [

    # ---------------------------
    # DETECTION PAGE
    # URL: /detection/
    # ---------------------------
    path('', views.detect, name='detect'),

    # ---------------------------
    # VIDEO STREAM
    # URL: /detection/video_feed/
    # ---------------------------
    path('video_feed/', views.video_feed, name='video_feed'),

    # ---------------------------
    # STATUS API
    # URL: /detection/status/
    # ---------------------------
    path('status/', views.get_status, name='status'),

    # ---------------------------
    # LOGS PAGE
    # URL: /detection/logs/
    # ---------------------------
    path('logs/', views.logs_view, name='logs'),
]
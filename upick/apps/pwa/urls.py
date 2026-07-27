from django.urls import path
from . import views

urlpatterns = [
    path('vapid-public-key/', views.VapidPublicKeyView.as_view(), name='vapid_public_key'),
    path('push/subscribe/', views.PushSubscribeView.as_view(), name='push_subscribe'),
    path('push/unsubscribe/', views.PushUnsubscribeView.as_view(), name='push_unsubscribe'),
    path('push/status/', views.PushStatusView.as_view(), name='push_status'),
    path('notifications/', views.NotificationSettingsView.as_view(), name='notification_settings'),
]

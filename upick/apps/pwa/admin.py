from django.contrib import admin
from .models import PushSubscription


@admin.register(PushSubscription)
class PushSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'is_active', 'created_at', 'updated_at', 'endpoint_short']
    list_filter = ['is_active', 'created_at']
    search_fields = ['user__username', 'user__email', 'endpoint']
    readonly_fields = ['endpoint', 'p256dh', 'auth', 'created_at', 'updated_at']
    ordering = ['-created_at']

    def endpoint_short(self, obj):
        return obj.endpoint[:80] + '...' if len(obj.endpoint) > 80 else obj.endpoint
    endpoint_short.short_description = 'Endpoint'

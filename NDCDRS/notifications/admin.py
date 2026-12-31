from django.contrib import admin
from .models import SentNotification

@admin.register(SentNotification)
class SentNotificationAdmin(admin.ModelAdmin):
    list_display = ('incident', 'channel', 'raci_role', 'recipient_name', 'status', 'demo_mode', 'sent_at')
    list_filter = ('status', 'channel', 'demo_mode')
    search_fields = ('recipient_name', 'recipient_address')
    readonly_fields = [f.name for f in SentNotification._meta.fields]

    def has_add_permission(self, request):
        return False

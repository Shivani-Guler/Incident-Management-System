from django.contrib import admin
from .models import Incident

@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ('ticket_id', 'title', 'source', 'priority', 'status', 'reporter', 'created_at')
    list_filter = ('status', 'priority', 'source')
    search_fields = ('ticket_id', 'title', 'details')
    readonly_fields = ('ticket_id', 'created_at', 'updated_at')

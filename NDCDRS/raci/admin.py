from django.contrib import admin
from .models import EscalationContact, RaciContact, RaciScenario, RaciSource, RaciTeamMember


class RaciScenarioInline(admin.TabularInline):
    model = RaciScenario
    extra = 1

class RaciContactInline(admin.TabularInline):
    model = RaciContact
    extra = 1

class RaciTeamMemberInline(admin.TabularInline):
    model = RaciTeamMember
    extra = 1

@admin.register(RaciSource)
class RaciSourceAdmin(admin.ModelAdmin):
    list_display = ('key', 'label', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    search_fields = ('key', 'label')
    inlines = [RaciScenarioInline, RaciContactInline, RaciTeamMemberInline]


@admin.register(EscalationContact)
class EscalationContactAdmin(admin.ModelAdmin):
    list_display = ('category', 'level', 'name', 'designation', 'phone', 'email')
    list_filter = ('category',)
    search_fields = ('category', 'name', 'designation', 'phone', 'email')
    ordering = ('category', 'order', 'id')

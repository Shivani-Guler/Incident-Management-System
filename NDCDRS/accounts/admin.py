from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'role', 'department', 'employee_id', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active')
    search_fields = ('email', 'first_name', 'last_name', 'employee_id')
    ordering = ('email',)
    readonly_fields = ('employee_id',)
    fieldsets = DjangoUserAdmin.fieldsets + (
        ('NDCDRS profile', {'fields': ('role', 'phone', 'color', 'department', 'employee_id')}),
    )
    # Bug fix: the base add_fieldsets only has username/password1/password2 —
    # first_name/last_name were missing here, which is why users created via
    # /admin/ previously ended up with a blank name (get_full_name() empty).
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ('Name', {'fields': ('first_name', 'last_name')}),
        ('NDCDRS profile', {'fields': ('email', 'role', 'phone', 'color', 'department', 'employee_id')}),
    )

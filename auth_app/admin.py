from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User

PROFILE_FIELDS = (
    "type", "file", "location", "tel", "description", "working_hours",
)


@admin.register(User)
class CoderrUserAdmin(UserAdmin):
    """Manage users including their profile data."""

    list_display = ("username", "email", "type", "is_staff")
    list_filter = ("type", "is_staff", "is_active")
    fieldsets = UserAdmin.fieldsets + (
        ("Profile", {"fields": PROFILE_FIELDS}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Profile", {"fields": ("type",)}),
    )

from django.contrib import admin

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Manage orders."""

    list_display = ("title", "customer_user", "business_user", "status")
    list_filter = ("status", "offer_type")
    search_fields = ("title",)

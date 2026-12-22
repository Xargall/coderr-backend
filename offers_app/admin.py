from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet

from .models import Offer, OfferDetail


class OfferDetailFormSet(BaseInlineFormSet):
    """Apply the offer type rule to the admin."""

    def clean(self):
        """Require each offer type exactly once."""
        super().clean()
        types = sorted(
            form.cleaned_data["offer_type"]
            for form in self.forms
            if form.cleaned_data.get("offer_type")
            and not form.cleaned_data.get("DELETE")
        )
        if types != sorted(name for name, _ in OfferDetail.OFFER_TYPES):
            raise ValidationError(
                "One basic, standard and premium detail needed."
            )


class OfferDetailInline(admin.StackedInline):
    """Edit the details directly inside their offer."""

    model = OfferDetail
    formset = OfferDetailFormSet
    extra = 3
    max_num = 3


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    """Manage offers with their details."""

    list_display = ("title", "user", "updated_at")
    search_fields = ("title", "description")
    inlines = [OfferDetailInline]

import django_filters

from core.validators import ID_VALIDATORS
from reviews_app.models import Review


class ReviewFilter(django_filters.FilterSet):
    """Filter reviews by business user or reviewer."""

    business_user_id = django_filters.NumberFilter(
        field_name="business_user_id", validators=ID_VALIDATORS
    )
    reviewer_id = django_filters.NumberFilter(
        field_name="reviewer_id", validators=ID_VALIDATORS
    )

    class Meta:
        model = Review
        fields = []

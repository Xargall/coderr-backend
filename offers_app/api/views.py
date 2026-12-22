from django.db.models import Min
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics
from rest_framework.permissions import (
    IsAuthenticated,
    IsAuthenticatedOrReadOnly,
)

from offers_app.models import Offer, OfferDetail

from .filters import OfferFilter
from .pagination import OfferPagination
from .permissions import IsBusinessOrReadOnly, IsOfferOwnerOrReadOnly
from .serializers import (
    OfferDetailSerializer,
    OfferListSerializer,
    OfferReadSerializer,
    OfferSerializer,
    OfferUpdateSerializer,
)


def annotated_offers():
    """Return offers with minimum price and delivery time."""
    return (
        Offer.objects.select_related("user")
        .prefetch_related("details")
        .annotate(
            min_price=Min("details__price"),
            min_delivery_time=Min("details__delivery_time_in_days"),
        )
    )


class OffersView(generics.ListCreateAPIView):
    """List offers or create a new one."""

    permission_classes = [IsAuthenticatedOrReadOnly, IsBusinessOrReadOnly]
    pagination_class = OfferPagination
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_class = OfferFilter
    search_fields = ["title", "description"]
    ordering_fields = ["updated_at", "min_price"]

    def get_queryset(self):
        """Return offers, most recently updated first."""
        return annotated_offers().order_by("-updated_at")

    def get_serializer_class(self):
        """Choose the serializer by request method."""
        if self.request.method == "POST":
            return OfferSerializer
        return OfferListSerializer

    def perform_create(self, serializer):
        """Save the offer with the current user as owner."""
        serializer.save(user=self.request.user)


class OfferView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete an offer."""

    permission_classes = [IsAuthenticated, IsOfferOwnerOrReadOnly]
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        """Return the annotated offers."""
        return annotated_offers()

    def get_serializer_class(self):
        """Choose the serializer by request method."""
        if self.request.method == "PATCH":
            return OfferUpdateSerializer
        return OfferReadSerializer


class OfferDetailView(generics.RetrieveAPIView):
    """Retrieve a single pricing tier."""

    queryset = OfferDetail.objects.all()
    serializer_class = OfferDetailSerializer
    permission_classes = [IsAuthenticated]

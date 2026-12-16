from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from offers_app.models import Offer

from .permissions import IsBusinessOrReadOnly
from .serializers import OfferSerializer


class OffersView(generics.ListCreateAPIView):
    queryset = Offer.objects.all()
    serializer_class = OfferSerializer
    permission_classes = [IsAuthenticated, IsBusinessOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

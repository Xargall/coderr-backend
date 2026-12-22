from django.db.models import Avg
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from auth_app.models import User
from offers_app.models import Offer
from reviews_app.models import Review


class BaseInfoView(APIView):
    """Public platform statistics."""

    permission_classes = [AllowAny]

    def get(self, request):
        """Return review, rating, business and offer totals."""
        average = Review.objects.aggregate(average=Avg("rating"))["average"] or 0.0
        return Response(
            {
                "review_count": Review.objects.count(),
                "average_rating": round(average, 1),
                "business_profile_count": User.objects.filter(type="business").count(),
                "offer_count": Offer.objects.count(),
            }
        )

from django.urls import path

from .views import OfferDetailView, OffersView, OfferView

urlpatterns = [
    path("offers/", OffersView.as_view(), name="offers"),
    path("offers/<int:pk>/", OfferView.as_view(), name="offer"),
    path(
        "offerdetails/<int:pk>/",
        OfferDetailView.as_view(),
        name="offer-detail",
    ),
]

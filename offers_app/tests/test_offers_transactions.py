from unittest.mock import patch

import pytest
from django.db import DatabaseError

from offers_app.models import Offer, OfferDetail


def test_failed_create_leaves_no_offer(business_client, offer_payload):
    original_save = OfferDetail.save

    def fail_on_standard(detail, *args, **kwargs):
        if detail.offer_type == "standard":
            raise DatabaseError("boom")
        original_save(detail, *args, **kwargs)

    with patch.object(OfferDetail, "save", fail_on_standard):
        with pytest.raises(DatabaseError):
            business_client.post("/api/offers/", offer_payload, format="json")
    assert not Offer.objects.exists()
    assert not OfferDetail.objects.exists()


@pytest.fixture
def offer_without_premium(offer):
    offer.details.get(offer_type="premium").delete()
    return offer


def test_failed_update_changes_nothing(business_client, offer_without_premium):
    offer = offer_without_premium
    basic = {"offer_type": "basic", "price": 150}
    premium = {"offer_type": "premium", "price": 600}
    body = {"title": "Changed", "details": [basic, premium]}
    url = f"/api/offers/{offer.id}/"
    response = business_client.patch(url, body, format="json")
    assert response.status_code == 400
    offer.refresh_from_db()
    assert offer.title == "Graphic Design Package"
    assert offer.details.get(offer_type="basic").price == 100

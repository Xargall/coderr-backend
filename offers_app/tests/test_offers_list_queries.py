from django.db import connection
from django.test.utils import CaptureQueriesContext

from offers_app.models import Offer, OfferDetail

URL = "/api/offers/"


def create_offers(user, amount):
    for number in range(amount):
        offer = Offer.objects.create(user=user, title=f"Offer {number}")
        OfferDetail.objects.create(
            offer=offer,
            title="Basic",
            revisions=1,
            delivery_time_in_days=3,
            price=100,
            features=[],
            offer_type="basic",
        )


def count_queries(client):
    with CaptureQueriesContext(connection) as context:
        client.get(URL)
    return len(context)


def test_list_query_count_does_not_grow(business_client, business_user):
    create_offers(business_user, 1)
    queries_for_one = count_queries(business_client)
    create_offers(business_user, 5)
    assert count_queries(business_client) == queries_for_one

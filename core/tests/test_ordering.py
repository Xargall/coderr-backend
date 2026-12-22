import pytest

from offers_app.models import Offer, OfferDetail
from orders_app.models import Order
from reviews_app.models import Review

OLD = "2020-01-01T00:00Z"


@pytest.mark.parametrize(
    "model, ordering",
    [
        (Offer, ["-updated_at"]),
        (OfferDetail, ["id"]),
        (Order, ["-created_at"]),
        (Review, ["-updated_at"]),
    ],
)
def test_default_ordering(model, ordering):
    assert model._meta.ordering == ordering


def test_orders_are_listed_newest_first(customer_client, offer_detail,
                                        customer_user):
    first = Order.from_detail(offer_detail, customer_user)
    second = Order.from_detail(offer_detail, customer_user)
    Order.objects.filter(pk=first.pk).update(created_at=OLD)
    response = customer_client.get("/api/orders/")
    assert [item["id"] for item in response.data] == [second.id, first.id]

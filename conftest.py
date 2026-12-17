import pytest
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from auth_app.models import User
from offers_app.models import Offer, OfferDetail
from orders_app.models import Order
from reviews_app.models import Review


@pytest.fixture
def customer_user(db):
    return User.objects.create_user(
        username="max", email="max@mail.de", password="pw12345", type="customer"
    )


@pytest.fixture
def business_user(db):
    return User.objects.create_user(username="biz", password="pw12345", type="business")


def make_client(user):
    token, _ = Token.objects.get_or_create(user=user)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    return client


@pytest.fixture
def business_client(business_user):
    return make_client(business_user)


@pytest.fixture
def customer_client(customer_user):
    return make_client(customer_user)


@pytest.fixture
def offer_payload():
    def detail(offer_type, price):
        return {
            "title": f"{offer_type.capitalize()} Design",
            "revisions": 2,
            "delivery_time_in_days": 5,
            "price": price,
            "features": ["Logo Design"],
            "offer_type": offer_type,
        }

    return {
        "title": "Graphic Design Package",
        "image": None,
        "description": "A comprehensive design package",
        "details": [
            detail("basic", 100),
            detail("standard", 200),
            detail("premium", 500),
        ],
    }


@pytest.fixture
def other_business_client(db):
    user = User.objects.create_user(
        username="biz2", password="pw12345", type="business"
    )
    return make_client(user)


@pytest.fixture
def offer(business_user):
    offer = Offer.objects.create(
        user=business_user,
        title="Graphic Design Package",
        description="A comprehensive design package",
    )
    for offer_type, price, days in [
        ("basic", 100, 7),
        ("standard", 200, 5),
        ("premium", 500, 3),
    ]:
        OfferDetail.objects.create(
            offer=offer,
            title=f"{offer_type.capitalize()} Design",
            revisions=2,
            delivery_time_in_days=days,
            price=price,
            features=["Logo Design"],
            offer_type=offer_type,
        )
    return offer


@pytest.fixture
def offer_detail(offer):
    return offer.details.get(offer_type="basic")


@pytest.fixture
def order(offer_detail, customer_user):
    return Order.from_detail(offer_detail, customer_user)


@pytest.fixture
def other_customer(db):
    return User.objects.create_user(
        username="cust2", password="pw12345", type="customer"
    )


@pytest.fixture
def other_customer_client(other_customer):
    return make_client(other_customer)


@pytest.fixture
def review(customer_user, business_user):
    return Review.objects.create(
        reviewer=customer_user,
        business_user=business_user,
        rating=4,
        description="Very professional service.",
    )

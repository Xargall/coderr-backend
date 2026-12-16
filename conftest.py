import pytest
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from auth_app.models import User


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

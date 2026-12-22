from django.contrib.auth.models import AnonymousUser
from rest_framework.test import APIRequestFactory

from offers_app.api.permissions import IsBusinessOrReadOnly

URL = "/api/offers/"


def test_anonymous_can_list_offers(client, offer):
    response = client.get(URL)
    assert response.status_code == 200
    assert response.json()["count"] == 1


def test_permission_rejects_anonymous_write():
    request = APIRequestFactory().post(URL)
    request.user = AnonymousUser()
    assert not IsBusinessOrReadOnly().has_permission(request, None)


def test_list_is_paginated_with_computed_fields(business_client, offer):
    response = business_client.get(URL)
    assert response.status_code == 200
    assert response.data["count"] == 1
    item = response.data["results"][0]
    assert item["min_price"] == 100
    assert item["min_delivery_time"] == 3
    assert item["user_details"]["username"] == "biz"
    assert len(item["details"]) == 3
    assert "url" in item["details"][0]


def test_filter_creator_id(customer_client, offer):
    response = customer_client.get(URL, {"creator_id": offer.user_id})
    assert response.data["count"] == 1
    assert customer_client.get(URL, {"creator_id": 9999}).data["count"] == 0


def test_filter_min_price(customer_client, offer):
    assert customer_client.get(URL, {"min_price": 50}).data["count"] == 1
    assert customer_client.get(URL, {"min_price": 150}).data["count"] == 0


def test_filter_max_delivery_time(customer_client, offer):
    response = customer_client.get(URL, {"max_delivery_time": 3})
    assert response.data["count"] == 1
    response = customer_client.get(URL, {"max_delivery_time": 2})
    assert response.data["count"] == 0


def test_search_in_title_and_description(customer_client, offer):
    response = customer_client.get(URL, {"search": "comprehensive"})
    assert response.data["count"] == 1
    assert customer_client.get(URL, {"search": "unknown"}).data["count"] == 0

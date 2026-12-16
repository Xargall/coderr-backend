URL = "/api/offers/"


def test_anonymous_gets_401(client):
    assert client.get(URL).status_code == 401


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
    assert customer_client.get(URL, {"creator_id": offer.user_id}).data["count"] == 1
    assert customer_client.get(URL, {"creator_id": 9999}).data["count"] == 0


def test_filter_min_price(customer_client, offer):
    assert customer_client.get(URL, {"min_price": 50}).data["count"] == 1
    assert customer_client.get(URL, {"min_price": 150}).data["count"] == 0


def test_filter_max_delivery_time(customer_client, offer):
    assert customer_client.get(URL, {"max_delivery_time": 3}).data["count"] == 1
    assert customer_client.get(URL, {"max_delivery_time": 2}).data["count"] == 0


def test_search_in_title_and_description(customer_client, offer):
    assert customer_client.get(URL, {"search": "comprehensive"}).data["count"] == 1
    assert customer_client.get(URL, {"search": "unknown"}).data["count"] == 0

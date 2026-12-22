def test_authenticated_gets_offer(customer_client, offer):
    response = customer_client.get(f"/api/offers/{offer.id}/")
    assert response.status_code == 200
    assert response.data["min_price"] == 100
    assert response.data["min_delivery_time"] == 3


def test_anonymous_gets_401(client, offer):
    assert client.get(f"/api/offers/{offer.id}/").status_code == 401


def test_unknown_offer_gets_404(customer_client):
    assert customer_client.get("/api/offers/9999/").status_code == 404


def detail_urls(data, prefix, offer):
    ids = offer.details.values_list("id", flat=True)
    assert [item["url"] for item in data["details"]] == [
        f"{prefix}/offerdetails/{pk}/" for pk in ids
    ]


def test_single_offer_has_absolute_detail_urls(business_client, offer):
    data = business_client.get(f"/api/offers/{offer.id}/").data
    detail_urls(data, "http://testserver/api", offer)


def test_offer_list_has_relative_detail_urls(business_client, offer):
    data = business_client.get("/api/offers/").data["results"][0]
    detail_urls(data, "", offer)

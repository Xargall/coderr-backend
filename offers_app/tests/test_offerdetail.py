def test_authenticated_gets_detail(customer_client, offer):
    detail = offer.details.first()
    response = customer_client.get(f"/api/offerdetails/{detail.id}/")
    assert response.status_code == 200
    assert response.data["offer_type"] == detail.offer_type


def test_anonymous_gets_401(client, offer):
    detail = offer.details.first()
    assert client.get(f"/api/offerdetails/{detail.id}/").status_code == 401


def test_unknown_detail_gets_404(customer_client):
    assert customer_client.get("/api/offerdetails/9999/").status_code == 404

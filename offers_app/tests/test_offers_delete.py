from offers_app.models import Offer


def test_owner_can_delete_offer(business_client, offer):
    response = business_client.delete(f"/api/offers/{offer.id}/")
    assert response.status_code == 204
    assert Offer.objects.count() == 0


def test_anonymous_gets_401(client, offer):
    assert client.delete(f"/api/offers/{offer.id}/").status_code == 401


def test_other_business_gets_403(other_business_client, offer):
    url = f"/api/offers/{offer.id}/"
    assert other_business_client.delete(url).status_code == 403


def test_unknown_offer_gets_404(business_client):
    assert business_client.delete("/api/offers/9999/").status_code == 404

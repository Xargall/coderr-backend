def patch_url(offer):
    return f"/api/offers/{offer.id}/"


def test_owner_can_update_offer_and_detail(business_client, offer):
    body = {
        "title": "Updated Package",
        "details": [{"offer_type": "basic", "price": 150}],
    }
    response = business_client.patch(patch_url(offer), body, format="json")
    assert response.status_code == 200
    assert response.data["title"] == "Updated Package"
    details = response.data["details"]
    basic = [d for d in details if d["offer_type"] == "basic"][0]
    assert basic["price"] == 150


def test_detail_without_offer_type_gets_400(business_client, offer):
    body = {"details": [{"price": 150}]}
    response = business_client.patch(patch_url(offer), body, format="json")
    assert response.status_code == 400


def test_unknown_offer_type_gets_400(business_client, offer):
    body = {"details": [{"offer_type": "premium-plus"}]}
    response = business_client.patch(patch_url(offer), body, format="json")
    assert response.status_code == 400


def test_anonymous_gets_401(client, offer):
    response = client.patch(
        patch_url(offer), {"title": "x"}, content_type="application/json"
    )
    assert response.status_code == 401


def test_other_business_gets_403(other_business_client, offer):
    response = other_business_client.patch(
        patch_url(offer), {"title": "x"}, format="json"
    )
    assert response.status_code == 403


def test_unknown_offer_gets_404(business_client):
    url = "/api/offers/9999/"
    response = business_client.patch(url, {"title": "x"}, format="json")
    assert response.status_code == 404


def test_duplicate_offer_type_gets_400(business_client, offer):
    body = {
        "details": [
            {"offer_type": "basic", "price": 150},
            {"offer_type": "basic", "price": 999},
        ]
    }
    response = business_client.patch(patch_url(offer), body, format="json")
    assert response.status_code == 400
    assert offer.details.get(offer_type="basic").price == 100


def test_multipart_patch_without_details(business_client, offer):
    body = {"title": "Image only"}
    response = business_client.patch(
        patch_url(offer), body, format="multipart"
    )
    assert response.status_code == 200
    assert offer.details.count() == 3

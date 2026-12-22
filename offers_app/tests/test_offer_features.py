import pytest

URL = "/api/offers/"
INVALID = ["x", "", {}, {"a": "b"}, 5, True, [1], ["ok", None], [["x"]]]


@pytest.mark.parametrize("features", INVALID)
def test_create_rejects_features(business_client, offer_payload, features):
    offer_payload["details"][0]["features"] = features
    response = business_client.post(URL, offer_payload, format="json")
    assert response.status_code == 400
    assert "features" in response.data["details"][0]


@pytest.mark.parametrize("features", INVALID)
def test_update_rejects_features(business_client, offer, features):
    body = {"details": [{"offer_type": "basic", "features": features}]}
    response = business_client.patch(
        f"{URL}{offer.id}/", body, format="json"
    )
    assert response.status_code == 400


def test_create_allows_empty_list(business_client, offer_payload):
    offer_payload["details"][0]["features"] = []
    response = business_client.post(URL, offer_payload, format="json")
    assert response.status_code == 201

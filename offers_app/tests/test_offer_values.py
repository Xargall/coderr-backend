import pytest

URL = "/api/offers/"

INVALID = [
    ("price", 0),
    ("price", -1),
    ("delivery_time_in_days", 0),
    ("delivery_time_in_days", -1),
    ("revisions", -2),
]


@pytest.mark.parametrize("field, value", INVALID)
def test_create_rejects_value(business_client, offer_payload, field, value):
    offer_payload["details"][0][field] = value
    response = business_client.post(URL, offer_payload, format="json")
    assert response.status_code == 400
    assert field in response.data["details"][0]


@pytest.mark.parametrize("field, value", INVALID)
def test_update_rejects_value(business_client, offer, field, value):
    body = {"details": [{"offer_type": "basic", field: value}]}
    response = business_client.patch(
        f"{URL}{offer.id}/", body, format="json"
    )
    assert response.status_code == 400


@pytest.mark.parametrize("revisions", [-1, 0])
def test_create_allows_revisions(business_client, offer_payload, revisions):
    offer_payload["details"][0]["revisions"] = revisions
    response = business_client.post(URL, offer_payload, format="json")
    assert response.status_code == 201

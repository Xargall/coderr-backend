URL = "/api/offers/"


def test_business_can_create_offer(business_client, offer_payload):
    response = business_client.post(URL, offer_payload, format="json")
    assert response.status_code == 201
    assert response.data["title"] == "Graphic Design Package"
    assert len(response.data["details"]) == 3


def test_anonymous_gets_401(client, offer_payload):
    response = client.post(URL, offer_payload, content_type="application/json")
    assert response.status_code == 401


def test_customer_gets_403(customer_client, offer_payload):
    response = customer_client.post(URL, offer_payload, format="json")
    assert response.status_code == 403


def test_missing_title_gets_400(business_client, offer_payload):
    del offer_payload["title"]
    response = business_client.post(URL, offer_payload, format="json")
    assert response.status_code == 400


def test_less_than_three_details_gets_400(business_client, offer_payload):
    offer_payload["details"] = offer_payload["details"][:2]
    response = business_client.post(URL, offer_payload, format="json")
    assert response.status_code == 400


def test_duplicate_offer_type_gets_400(business_client, offer_payload):
    offer_payload["details"][1]["offer_type"] = "basic"
    response = business_client.post(URL, offer_payload, format="json")
    assert response.status_code == 400
    assert "details" in response.data


def test_fourth_duplicate_detail_gets_400(business_client, offer_payload):
    offer_payload["details"].append(offer_payload["details"][0])
    response = business_client.post(URL, offer_payload, format="json")
    assert response.status_code == 400

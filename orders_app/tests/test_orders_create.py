URL = "/api/orders/"


def test_customer_can_create_order(
    customer_client, offer_detail, customer_user, business_user
):
    response = customer_client.post(
        URL, {"offer_detail_id": offer_detail.id}, format="json"
    )
    assert response.status_code == 201
    assert response.data["status"] == "in_progress"
    assert response.data["price"] == 100
    assert response.data["customer_user"] == customer_user.id
    assert response.data["business_user"] == business_user.id


def test_anonymous_gets_401(client, offer_detail):
    response = client.post(
        URL,
        {"offer_detail_id": offer_detail.id},
        content_type="application/json",
    )
    assert response.status_code == 401


def test_business_gets_403(business_client, offer_detail):
    response = business_client.post(
        URL, {"offer_detail_id": offer_detail.id}, format="json"
    )
    assert response.status_code == 403


def test_missing_offer_detail_id_gets_400(customer_client):
    response = customer_client.post(URL, {}, format="json")
    assert response.status_code == 400


def test_unknown_offer_detail_gets_404(customer_client):
    body = {"offer_detail_id": 9999}
    response = customer_client.post(URL, body, format="json")
    assert response.status_code == 404


def test_order_str(order):
    assert str(order) == f"{order.title} ({order.status})"

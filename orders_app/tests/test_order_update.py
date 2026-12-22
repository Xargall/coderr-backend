def url(order_id):
    return f"/api/orders/{order_id}/"


def test_business_can_update_status(business_client, order):
    response = business_client.patch(
        url(order.id), {"status": "completed"}, format="json"
    )
    assert response.status_code == 200
    assert response.data["status"] == "completed"


def test_customer_gets_403(customer_client, order):
    response = customer_client.patch(
        url(order.id), {"status": "completed"}, format="json"
    )
    assert response.status_code == 403


def test_other_business_gets_403(other_business_client, order):
    response = other_business_client.patch(
        url(order.id), {"status": "completed"}, format="json"
    )
    assert response.status_code == 403


def test_anonymous_gets_401(client, order):
    body = {"status": "completed"}
    response = client.patch(
        url(order.id), body, content_type="application/json"
    )
    assert response.status_code == 401


def test_invalid_status_gets_400(business_client, order):
    response = business_client.patch(
        url(order.id), {"status": "nonsense"}, format="json"
    )
    assert response.status_code == 400


def test_other_fields_get_400(business_client, order):
    response = business_client.patch(
        url(order.id), {"price": 1}, format="json"
    )
    assert response.status_code == 400


def test_unknown_order_gets_404(business_client):
    response = business_client.patch(
        url(9999), {"status": "completed"}, format="json"
    )
    assert response.status_code == 404


def test_patch_without_status_gets_400(business_client, order):
    response = business_client.patch(url(order.id), {}, format="json")
    assert response.status_code == 400
    assert "status" in str(response.data)


def test_status_with_other_field_gets_400(business_client, order):
    body = {"status": "completed", "price": 1}
    response = business_client.patch(url(order.id), body, format="json")
    assert response.status_code == 400
    order.refresh_from_db()
    assert order.status == "in_progress"

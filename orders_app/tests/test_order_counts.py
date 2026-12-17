def test_order_count_counts_in_progress(customer_client, business_user, order):
    response = customer_client.get(f"/api/order-count/{business_user.id}/")
    assert response.status_code == 200
    assert response.data == {"order_count": 1}


def test_completed_order_count(customer_client, business_user, order):
    order.status = "completed"
    order.save()
    response = customer_client.get(f"/api/completed-order-count/{business_user.id}/")
    assert response.data == {"completed_order_count": 1}
    assert customer_client.get(f"/api/order-count/{business_user.id}/").data == {
        "order_count": 0
    }


def test_unknown_business_user_gets_404(customer_client):
    assert customer_client.get("/api/order-count/9999/").status_code == 404


def test_customer_id_gets_404(customer_client, customer_user):
    assert (
        customer_client.get(f"/api/order-count/{customer_user.id}/").status_code == 404
    )


def test_anonymous_gets_401(client, business_user):
    assert (
        client.get(f"/api/completed-order-count/{business_user.id}/").status_code == 401
    )

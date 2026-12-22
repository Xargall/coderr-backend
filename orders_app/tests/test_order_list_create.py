URL = "/api/orders/"


def test_customer_sees_own_orders(customer_client, order):
    response = customer_client.get(URL)
    assert response.status_code == 200
    assert [item["id"] for item in response.data] == [order.id]


def test_business_sees_own_orders(business_client, order):
    response = business_client.get(URL)
    assert len(response.data) == 1


def test_other_business_sees_nothing(other_business_client, order):
    response = other_business_client.get(URL)
    assert response.status_code == 200
    assert response.data == []


def test_anonymous_gets_401(client):
    assert client.get(URL).status_code == 401

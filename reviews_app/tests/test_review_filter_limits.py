import pytest

URL = "/api/reviews/"
HUGE = "9" * 30


@pytest.mark.parametrize("name", ["business_user_id", "reviewer_id"])
@pytest.mark.parametrize("value", [HUGE, f"-{HUGE}", "1e40"])
def test_huge_id_filter_gets_400(customer_client, review, name, value):
    response = customer_client.get(URL, {name: value})
    assert response.status_code == 400
    assert name in response.json()

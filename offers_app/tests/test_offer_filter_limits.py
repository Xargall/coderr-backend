import pytest

URL = "/api/offers/"
HUGE = "9" * 30


@pytest.mark.parametrize("value", [HUGE, f"-{HUGE}", "1e40"])
def test_huge_creator_id_gets_400(client, offer, value):
    response = client.get(URL, {"creator_id": value})
    assert response.status_code == 400
    assert "creator_id" in response.json()


@pytest.mark.parametrize(
    "name, value, count",
    [("min_price", HUGE, 0), ("min_price", f"-{HUGE}", 1),
     ("max_delivery_time", HUGE, 1), ("max_delivery_time", f"-{HUGE}", 0)],
)
def test_huge_range_filter_stays_valid(client, offer, name, value, count):
    response = client.get(URL, {name: value})
    assert response.status_code == 200
    assert response.json()["count"] == count

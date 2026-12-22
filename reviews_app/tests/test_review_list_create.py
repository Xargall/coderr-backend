import pytest
from reviews_app.models import Review

URL = "/api/reviews/"


@pytest.fixture
def payload(business_user):
    return {
        "business_user": business_user.id,
        "rating": 4,
        "description": "Great work",
    }


def test_customer_can_create_review(customer_client, payload, customer_user):
    response = customer_client.post(URL, payload, format="json")
    assert response.status_code == 201
    assert response.data["reviewer"] == customer_user.id
    assert response.data["rating"] == 4


def test_anonymous_gets_401_on_create(client, payload):
    response = client.post(URL, payload, content_type="application/json")
    assert response.status_code == 401


def test_business_gets_403(business_client, payload):
    assert business_client.post(URL, payload, format="json").status_code == 403


@pytest.mark.parametrize("rating", [0, 6])
def test_invalid_rating_gets_400(customer_client, payload, rating):
    payload["rating"] = rating
    assert customer_client.post(URL, payload, format="json").status_code == 400


@pytest.mark.parametrize("field", ["business_user", "rating", "description"])
def test_missing_field_gets_400(customer_client, payload, field):
    del payload[field]
    assert customer_client.post(URL, payload, format="json").status_code == 400


def test_second_review_gets_400(customer_client, payload, review):
    assert customer_client.post(URL, payload, format="json").status_code == 400


def test_reviewing_a_customer_gets_400(
    customer_client, payload, other_customer
):
    payload["business_user"] = other_customer.id
    assert customer_client.post(URL, payload, format="json").status_code == 400


def test_review_str(review):
    assert str(review) == f"{review.reviewer} -> {review.business_user} (4)"


def make_second_review(other_customer, business_user):
    return Review.objects.create(
        reviewer=other_customer,
        business_user=business_user,
        rating=5,
        description="Excellent",
    )


def test_list_is_plain_list(customer_client, review):
    response = customer_client.get(URL)
    assert response.status_code == 200
    assert [item["id"] for item in response.data] == [review.id]


def test_anonymous_gets_401(client):
    assert client.get(URL).status_code == 401


def test_filter_by_business_user(customer_client, review, business_user):
    params = {"business_user_id": business_user.id}
    assert len(customer_client.get(URL, params).data) == 1
    assert customer_client.get(URL, {"business_user_id": 9999}).data == []


def test_filter_by_reviewer(customer_client, review, customer_user):
    params = {"reviewer_id": customer_user.id}
    assert len(customer_client.get(URL, params).data) == 1
    assert customer_client.get(URL, {"reviewer_id": 9999}).data == []


def test_ordering_by_rating(
    customer_client, review, other_customer, business_user
):
    second = make_second_review(other_customer, business_user)
    ascending = customer_client.get(URL, {"ordering": "rating"}).data
    descending = customer_client.get(URL, {"ordering": "-rating"}).data
    assert [item["id"] for item in ascending] == [review.id, second.id]
    assert [item["id"] for item in descending] == [second.id, review.id]


def test_default_ordering_is_newest_update_first(
    customer_client, review, other_customer, business_user
):
    second = make_second_review(other_customer, business_user)
    Review.objects.filter(pk=second.pk).update(updated_at="2020-01-01T00:00Z")
    response = customer_client.get(URL)
    assert [item["id"] for item in response.data] == [review.id, second.id]
    Review.objects.filter(pk=review.pk).update(updated_at="2019-01-01T00:00Z")
    response = customer_client.get(URL)
    assert [item["id"] for item in response.data] == [second.id, review.id]

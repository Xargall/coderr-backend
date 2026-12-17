from auth_app.models import User
from reviews_app.models import Review

URL = "/api/base-info/"


def test_empty_platform(client, db):
    response = client.get(URL)
    assert response.status_code == 200
    assert response.data == {
        "review_count": 0,
        "average_rating": 0.0,
        "business_profile_count": 0,
        "offer_count": 0,
    }


def test_counts(client, review, offer):
    data = client.get(URL).data
    assert data["review_count"] == 1
    assert data["average_rating"] == 4.0
    assert data["business_profile_count"] == 1
    assert data["offer_count"] == 1


def test_average_rating_is_rounded_to_one_decimal(
    client, review, other_customer, business_user
):
    third = User.objects.create_user(
        username="cust3", password="pw12345", type="customer"
    )
    for reviewer in (other_customer, third):
        Review.objects.create(
            reviewer=reviewer,
            business_user=business_user,
            rating=5,
            description="Great",
        )
    assert client.get(URL).data["average_rating"] == 4.7

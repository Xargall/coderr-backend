def url(review_id):
    return f"/api/reviews/{review_id}/"


def test_owner_can_update(customer_client, review):
    response = customer_client.patch(
        url(review.id), {"rating": 5, "description": "Even better"}, format="json"
    )
    assert response.status_code == 200
    assert response.data["rating"] == 5
    assert response.data["description"] == "Even better"


def test_other_customer_gets_403_on_update(other_customer_client, review):
    assert (
        other_customer_client.patch(
            url(review.id), {"rating": 1}, format="json"
        ).status_code
        == 403
    )


def test_anonymous_gets_401_on_update(client, review):
    response = client.patch(
        url(review.id), {"rating": 1}, content_type="application/json"
    )
    assert response.status_code == 401


def test_invalid_rating_gets_400(customer_client, review):
    assert (
        customer_client.patch(url(review.id), {"rating": 6}, format="json").status_code
        == 400
    )


def test_unknown_review_gets_404_on_update(customer_client):
    assert (
        customer_client.patch(url(9999), {"rating": 3}, format="json").status_code
        == 404
    )


def test_other_fields_are_ignored(
    customer_client, review, business_user, customer_user
):
    customer_client.patch(
        url(review.id), {"business_user": customer_user.id}, format="json"
    )
    review.refresh_from_db()
    assert review.business_user == business_user


from reviews_app.models import Review


def url(review_id):
    return f"/api/reviews/{review_id}/"


def test_owner_can_delete(customer_client, review):
    assert customer_client.delete(url(review.id)).status_code == 204
    assert not Review.objects.filter(pk=review.id).exists()


def test_other_customer_gets_403(other_customer_client, review):
    assert other_customer_client.delete(url(review.id)).status_code == 403


def test_anonymous_gets_401(client, review):
    assert client.delete(url(review.id)).status_code == 401


def test_unknown_review_gets_404(customer_client):
    assert customer_client.delete(url(9999)).status_code == 404

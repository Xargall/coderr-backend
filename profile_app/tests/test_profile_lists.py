import pytest
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from auth_app.models import User


@pytest.fixture
def users():
    business = User.objects.create_user(
        username="biz", password="pw12345", type="business"
    )
    customer = User.objects.create_user(
        username="cust", password="pw12345", type="customer"
    )
    return business, customer


@pytest.fixture
def auth_client(users):
    client = APIClient()
    token = Token.objects.create(user=users[0])
    client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    return client


@pytest.mark.django_db
def test_business_list_success(auth_client, users):
    response = auth_client.get(reverse("profiles-business"))
    assert response.status_code == 200
    assert [p["username"] for p in response.data] == ["biz"]
    assert response.data[0]["type"] == "business"


@pytest.mark.django_db
def test_customer_list_success(auth_client, users):
    response = auth_client.get(reverse("profiles-customer"))
    assert response.status_code == 200
    assert [p["username"] for p in response.data] == ["cust"]


@pytest.mark.django_db
@pytest.mark.parametrize("name", ["profiles-business", "profiles-customer"])
def test_lists_unauthenticated(name):
    assert APIClient().get(reverse(name)).status_code == 401


@pytest.mark.django_db
def test_business_list_hides_email_and_created_at(auth_client, users):
    response = auth_client.get(reverse("profiles-business"))
    assert set(response.data[0]) == {
        "user", "username", "first_name", "last_name", "file",
        "location", "tel", "description", "working_hours", "type",
    }


@pytest.mark.django_db
def test_other_profile_responses_keep_email_and_created_at(
    auth_client, users
):
    detail = reverse("profile-detail", args=[users[0].id])
    for data in (auth_client.get(detail).data,
                 auth_client.get(reverse("profiles-customer")).data[0]):
        assert {"email", "created_at"} <= set(data)


@pytest.mark.django_db
def test_business_list_text_fields_are_never_null(auth_client, users):
    profile = auth_client.get(reverse("profiles-business")).data[0]
    for field in ["first_name", "last_name", "location", "tel",
                  "description", "working_hours"]:
        assert profile[field] == ""

import pytest
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from auth_app.models import User


@pytest.fixture
def user():
    return User.objects.create_user(
        username="max",
        email="max@mail.de",
        password="pw12345",
        type="business",
    )


@pytest.fixture
def auth_client(user):
    client = APIClient()
    token = Token.objects.create(user=user)
    client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    return client


@pytest.mark.django_db
def test_profile_get_success(auth_client, user):
    response = auth_client.get(reverse("profile-detail", args=[user.id]))
    assert response.status_code == 200
    assert response.data["username"] == "max"
    assert response.data["type"] == "business"


@pytest.mark.django_db
def test_profile_get_empty_fields_are_strings(auth_client, user):
    data = auth_client.get(reverse("profile-detail", args=[user.id])).data
    fields = [
        "first_name", "last_name", "location",
        "tel", "description", "working_hours",
    ]
    for field in fields:
        assert data[field] == ""


@pytest.mark.django_db
def test_profile_get_unauthenticated(user):
    url = reverse("profile-detail", args=[user.id])
    assert APIClient().get(url).status_code == 401


@pytest.mark.django_db
def test_profile_get_not_found(auth_client):
    url = reverse("profile-detail", args=[9999])
    assert auth_client.get(url).status_code == 404

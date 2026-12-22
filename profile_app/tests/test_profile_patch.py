import pytest
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from auth_app.models import User


def make_client(user):
    client = APIClient()
    token = Token.objects.create(user=user)
    client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    return client


@pytest.fixture
def user():
    return User.objects.create_user(
        username="max",
        email="max@mail.de",
        password="pw12345",
        type="business",
    )


@pytest.fixture
def other():
    return User.objects.create_user(
        username="jane",
        email="jane@mail.de",
        password="pw12345",
        type="customer",
    )


@pytest.mark.django_db
def test_profile_patch_success(user):
    url = reverse("profile-detail", args=[user.id])
    data = {"first_name": "Max", "location": "Berlin", "email": "new@mail.de"}
    response = make_client(user).patch(url, data, format="json")
    assert response.status_code == 200
    assert response.data["location"] == "Berlin"
    user.refresh_from_db()
    assert user.email == "new@mail.de"


@pytest.mark.django_db
def test_profile_patch_foreign_profile(user, other):
    url = reverse("profile-detail", args=[other.id])
    response = make_client(user).patch(
        url, {"location": "Hack"}, format="json"
    )
    assert response.status_code == 403


@pytest.mark.django_db
def test_profile_patch_unauthenticated(user):
    url = reverse("profile-detail", args=[user.id])
    response = APIClient().patch(url, {"location": "X"}, format="json")
    assert response.status_code == 401


@pytest.mark.django_db
def test_profile_patch_not_found(user):
    url = reverse("profile-detail", args=[9999])
    assert make_client(user).patch(url, {}, format="json").status_code == 404


@pytest.mark.django_db
@pytest.mark.parametrize("email", ["jane@mail.de", "JANE@mail.de"])
def test_profile_patch_taken_email(user, other, email):
    url = reverse("profile-detail", args=[user.id])
    response = make_client(user).patch(url, {"email": email}, format="json")
    assert response.status_code == 400
    assert "email" in response.data
    user.refresh_from_db()
    assert user.email == "max@mail.de"


@pytest.mark.django_db
def test_profile_patch_own_email(user):
    url = reverse("profile-detail", args=[user.id])
    data = {"email": "max@mail.de"}
    response = make_client(user).patch(url, data, format="json")
    assert response.status_code == 200


@pytest.mark.django_db
def test_profile_patch_empty_email(user):
    url = reverse("profile-detail", args=[user.id])
    response = make_client(user).patch(url, {"email": ""}, format="json")
    assert response.status_code == 400
    assert "email" in response.data

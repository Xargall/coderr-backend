import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from auth_app.models import User

VALID = {
    "username": "exampleUsername",
    "email": "example@mail.de",
    "password": "examplePassword",
    "repeated_password": "examplePassword",
    "type": "customer",
}


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def url():
    return reverse("registration")


@pytest.mark.django_db
def test_registration_success(client, url):
    response = client.post(url, VALID, format="json")
    assert response.status_code == 201
    assert set(response.data) == {"token", "username", "email", "user_id"}
    assert User.objects.filter(username="exampleUsername").exists()


@pytest.mark.django_db
def test_registration_password_mismatch(client, url):
    data = {**VALID, "repeated_password": "other"}
    assert client.post(url, data, format="json").status_code == 400


@pytest.mark.django_db
def test_registration_duplicate_username(client, url):
    client.post(url, VALID, format="json")
    data = {**VALID, "email": "other@mail.de"}
    assert client.post(url, data, format="json").status_code == 400


@pytest.mark.django_db
def test_registration_duplicate_email(client, url):
    client.post(url, VALID, format="json")
    data = {**VALID, "username": "other"}
    assert client.post(url, data, format="json").status_code == 400


@pytest.mark.django_db
def test_registration_invalid_type(client, url):
    data = {**VALID, "type": "admin"}
    assert client.post(url, data, format="json").status_code == 400


@pytest.mark.django_db
def test_registration_rejects_empty_email(client):
    body = {"username": "no_mail", "email": "", "password": "pw",
            "repeated_password": "pw", "type": "customer"}
    response = client.post(
        "/api/registration/", body, content_type="application/json"
    )
    assert response.status_code == 400
    assert "email" in response.json()

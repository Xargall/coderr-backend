import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from auth_app.models import User


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def url():
    return reverse("login")


@pytest.fixture
def user():
    return User.objects.create_user(
        username="exampleUsername",
        email="example@mail.de",
        password="examplePassword",
        type="customer",
    )


@pytest.mark.django_db
def test_login_success(client, url, user):
    data = {"username": "exampleUsername", "password": "examplePassword"}
    response = client.post(url, data, format="json")
    assert response.status_code == 200
    assert set(response.data) == {"token", "username", "email", "user_id"}
    assert response.data["user_id"] == user.id


@pytest.mark.django_db
def test_login_wrong_password(client, url, user):
    data = {"username": "exampleUsername", "password": "wrong"}
    assert client.post(url, data, format="json").status_code == 400


@pytest.mark.django_db
def test_login_unknown_user(client, url):
    data = {"username": "nobody", "password": "examplePassword"}
    assert client.post(url, data, format="json").status_code == 400


@pytest.mark.django_db
def test_login_missing_fields(client, url):
    assert client.post(url, {}, format="json").status_code == 400

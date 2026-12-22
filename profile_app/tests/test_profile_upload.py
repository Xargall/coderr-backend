from importlib import reload

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import clear_url_caches, reverse

import core.urls

PNG = b"\x89PNG\r\n\x1a\n" + b"data"
JPEG = b"\xff\xd8\xff\xe0" + b"data"
GIF = b"GIF89a" + b"data"
WEBP = b"RIFF\x00\x00\x00\x00WEBPdata"


@pytest.fixture(autouse=True)
def media_root(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


def reload_urls():
    clear_url_caches()
    reload(core.urls)


@pytest.fixture
def debug_urls(settings):
    settings.DEBUG = True
    reload_urls()
    yield
    settings.DEBUG = False
    reload_urls()


def upload(client, user, name, content):
    url = reverse("profile-detail", args=[user.id])
    data = {"file": SimpleUploadedFile(name, content)}
    return client.patch(url, data, format="multipart")


@pytest.mark.parametrize(
    "name, content",
    [("a.png", PNG), ("a.JPG", JPEG), ("a.jpeg", JPEG),
     ("a.gif", GIF), ("a.webp", WEBP)],
)
def test_upload_image(business_client, business_user, name, content):
    response = upload(business_client, business_user, name, content)
    assert response.status_code == 200
    assert "/media/profile_pictures/" in response.data["file"]


@pytest.mark.parametrize(
    "name, content",
    [("a.txt", b"hello"), ("a.png", b"<script></script>"),
     ("a.html", PNG), ("a.svg", b"<svg></svg>")],
)
def test_upload_non_image(business_client, business_user, name, content):
    response = upload(business_client, business_user, name, content)
    assert response.status_code == 400
    assert "file" in response.data


def test_remove_file(business_client, business_user):
    url = reverse("profile-detail", args=[business_user.id])
    response = business_client.patch(url, {"file": None}, format="json")
    assert response.status_code == 200


def test_media_served_in_debug(client, media_root, debug_urls):
    (media_root / "a.png").write_bytes(PNG)
    response = client.get("/media/a.png")
    assert response.status_code == 200
    assert b"".join(response.streaming_content) == PNG

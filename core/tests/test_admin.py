import pytest
from django.conf import settings
from django.urls import reverse

from auth_app.models import User
from offers_app.models import Offer

MODELS = [
    "auth_app_user",
    "offers_app_offer",
    "orders_app_order",
    "reviews_app_review",
]


@pytest.mark.parametrize("model", MODELS)
def test_list_and_add_pages(admin_client, model):
    for page in ("changelist", "add"):
        response = admin_client.get(reverse(f"admin:{model}_{page}"))
        assert response.status_code == 200


def test_change_pages(admin_client, order, review):
    objects = {
        "auth_app_user": review.reviewer,
        "offers_app_offer": Offer.objects.get(),
        "orders_app_order": order,
        "reviews_app_review": review,
    }
    for model, obj in objects.items():
        url = reverse(f"admin:{model}_change", args=[obj.pk])
        assert admin_client.get(url).status_code == 200


def test_add_user_with_type(admin_client):
    data = {
        "username": "new_biz",
        "usable_password": "true",
        "password1": "Secure-pass-123",
        "password2": "Secure-pass-123",
        "type": "business",
    }
    response = admin_client.post(reverse("admin:auth_app_user_add"), data)
    assert response.status_code == 302
    user = User.objects.get(username="new_biz")
    assert user.type == "business"
    assert user.check_password("Secure-pass-123")


def offer_form(user, types):
    data = {
        "user": user.pk,
        "title": "Admin offer",
        "details-TOTAL_FORMS": len(types),
        "details-INITIAL_FORMS": 0,
    }
    for index, offer_type in enumerate(types):
        fields = {"title": "T", "revisions": 1, "delivery_time_in_days": 1,
                  "price": 10, "features": "[\"a\"]", "offer_type": offer_type}
        data.update({f"details-{index}-{k}": v for k, v in fields.items()})
    return data


@pytest.mark.parametrize(
    "types, status",
    [(["basic", "standard", "premium"], 302),
     (["basic", "basic", "premium"], 200),
     (["basic"], 200)],
)
def test_add_offer_checks_types(admin_client, business_user, types, status):
    url = reverse("admin:offers_app_offer_add")
    response = admin_client.post(url, offer_form(business_user, types))
    assert response.status_code == status
    assert Offer.objects.exists() is (status == 302)


def test_static_root_is_set():
    assert settings.STATIC_ROOT == settings.BASE_DIR / "staticfiles"

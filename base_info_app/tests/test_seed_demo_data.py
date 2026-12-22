from django.core.management import call_command

from auth_app.models import User
from offers_app.models import Offer
from orders_app.models import Order
from reviews_app.models import Review


def test_seed_demo_data_is_idempotent(db):
    call_command("seed_demo_data")
    call_command("seed_demo_data")
    assert User.objects.count() == 6
    assert Offer.objects.count() == 3
    assert Order.objects.count() == 4
    assert Review.objects.count() == 5

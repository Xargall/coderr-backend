from django.core.management.base import BaseCommand

from auth_app.models import User
from offers_app.models import Offer, OfferDetail
from orders_app.models import Order
from reviews_app.models import Review

PASSWORD = "demo12345"

USERS = [
    ("lena_vogel", "business", "Lena", "Vogel"),
    ("jonas_fischer", "customer", "Jonas", "Fischer"),
    ("sophie_braun", "business", "Sophie", "Braun"),
    ("daniel_weber", "business", "Daniel", "Weber"),
    ("anna_klein", "customer", "Anna", "Klein"),
    ("tom_berger", "customer", "Tom", "Berger"),
]
OFFERS = [
    (
        "lena_vogel",
        "Logo Design Package",
        "Brand identity from sketch to final files.",
    ),
    (
        "sophie_braun",
        "Website Design",
        "Clean, responsive designs for your business.",
    ),
    (
        "daniel_weber",
        "Backend API Development",
        "REST APIs with Django and tests.",
    ),
]
TIERS = [("basic", 100, 7, 1), ("standard", 200, 5, 3), ("premium", 500, 3, 5)]
ORDERS = [
    ("jonas_fischer", 0, "in_progress"),
    ("anna_klein", 1, "completed"),
    ("tom_berger", 2, "completed"),
    ("jonas_fischer", 2, "completed"),
]
REVIEWS = [
    ("anna_klein", "lena_vogel", 5, "Fantastic logo, fast delivery!"),
    ("tom_berger", "lena_vogel", 4, "Very professional and friendly."),
    ("jonas_fischer", "sophie_braun", 5,
     "Great website, exactly what I wanted."),
    ("anna_klein", "daniel_weber", 4, "Clean code and good communication."),
    ("tom_berger", "sophie_braun", 3, "Good result, a bit slow."),
]


def create_user(username, user_type, first, last):
    """Return the demo user, creating it if missing."""
    defaults = {"type": user_type, "email": f"{username}@example.com",
                "first_name": first, "last_name": last}
    user, created = User.objects.get_or_create(
        username=username, defaults=defaults
    )
    if created:
        user.set_password(PASSWORD)
        user.save()
    return user


def create_users():
    """Create missing demo users and return them by username."""
    return {entry[0]: create_user(*entry) for entry in USERS}


def create_details(offer, factor):
    """Create the three tiers of an offer, prices scaled by factor."""
    for offer_type, price, days, revisions in TIERS:
        OfferDetail.objects.create(
            offer=offer,
            title=f"{offer_type.capitalize()} {offer.title}",
            revisions=revisions,
            delivery_time_in_days=days,
            price=price * factor,
            features=["Source files", "Support"],
            offer_type=offer_type,
        )


def create_offers(users):
    """Create missing demo offers including their details."""
    offers = []
    for factor, (owner, title, description) in enumerate(OFFERS, start=1):
        offer, created = Offer.objects.get_or_create(
            user=users[owner],
            title=title,
            defaults={"description": description},
        )
        if created:
            create_details(offer, factor)
        offers.append(offer)
    return offers


def create_orders(users, offers):
    """Create demo orders with their status."""
    for customer, offer_index, status in ORDERS:
        detail = offers[offer_index].details.get(offer_type="basic")
        order = Order.from_detail(detail, users[customer])
        Order.objects.filter(pk=order.pk).update(status=status)


def create_reviews(users):
    """Create missing demo reviews."""
    for reviewer, business, rating, text in REVIEWS:
        Review.objects.get_or_create(
            reviewer=users[reviewer],
            business_user=users[business],
            defaults={"rating": rating, "description": text},
        )


class Command(BaseCommand):
    """Seed the database with demo data."""

    help = "Create demo users, offers, orders and reviews."

    def handle(self, *args, **options):
        """Create all demo data, orders only if none exist."""
        users = create_users()
        offers = create_offers(users)
        if not Order.objects.exists():
            create_orders(users, offers)
        create_reviews(users)
        self.stdout.write(self.style.SUCCESS("Demo data created."))

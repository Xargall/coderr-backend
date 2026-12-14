from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user with a type (customer or business)."""
    TYPE_CHOICES = [("customer", "Customer"), ("business", "Business")]

    type = models.CharField(max_length=10, choices=TYPE_CHOICES)

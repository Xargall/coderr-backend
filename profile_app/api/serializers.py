from rest_framework import serializers

from auth_app.models import User
from .validators import validate_image


class ProfileSerializer(serializers.ModelSerializer):
    """Serialize a user as a profile."""

    user = serializers.IntegerField(source="id", read_only=True)

    class Meta:
        model = User
        fields = [
            "user", "username", "first_name", "last_name", "file",
            "location", "tel", "description", "working_hours",
            "type", "email", "created_at",
        ]
        read_only_fields = ["username", "type", "created_at"]
        extra_kwargs = {
            "file": {"validators": [validate_image]},
            "email": {"allow_blank": False},
        }

    def validate_email(self, value):
        """Ensure no other user has this email."""
        others = User.objects.exclude(pk=self.instance.pk)
        if others.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email already exists.")
        return value


class BusinessProfileListSerializer(serializers.ModelSerializer):
    """Serialize a business profile for the public list."""

    user = serializers.IntegerField(source="id", read_only=True)

    class Meta:
        model = User
        fields = [
            "user", "username", "first_name", "last_name", "file",
            "location", "tel", "description", "working_hours", "type",
        ]

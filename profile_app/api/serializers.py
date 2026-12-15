from rest_framework import serializers

from auth_app.models import User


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
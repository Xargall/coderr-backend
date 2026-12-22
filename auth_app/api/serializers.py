from rest_framework import serializers
from django.contrib.auth import authenticate

from auth_app.models import User


class RegistrationSerializer(serializers.ModelSerializer):
    """Validate and create a new user from registration data."""

    repeated_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password", "repeated_password", "type"]
        extra_kwargs = {
            "password": {"write_only": True},
            "email": {"required": True, "allow_blank": False},
        }

    def validate_email(self, value):
        """Ensure the email is not already in use."""

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email already exists.")
        return value

    def validate(self, data):
        """Ensure password and repeated password match."""

        if data["password"] != data["repeated_password"]:
            raise serializers.ValidationError("Passwords do not match.")
        return data

    def create(self, validated_data):
        """Create the user with a hashed password."""

        validated_data.pop("repeated_password")
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    """Validate login credentials and attach the user."""

    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        """Authenticate the user or raise a validation error."""
        user = authenticate(
            username=data["username"], password=data["password"]
        )
        if user is None:
            raise serializers.ValidationError("Invalid credentials.")
        data["user"] = user
        return data

from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import RetrieveUpdateAPIView, ListAPIView

from auth_app.models import User
from .serializers import (
    BusinessProfileListSerializer,
    ProfileSerializer,
)
from .permissions import IsProfileOwner


class ProfileDetailView(RetrieveUpdateAPIView):
    """Return or update the profile of a single user."""

    queryset = User.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated, IsProfileOwner]
    http_method_names = ["get", "patch"]


class ProfileListView(ListAPIView):
    """List all profiles of one user type."""

    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]
    user_type = None

    def get_queryset(self):
        """Return only the users of the configured type"""
        return User.objects.filter(type=self.user_type)


class BusinessProfileListView(ProfileListView):
    """List all business profiles."""

    serializer_class = BusinessProfileListSerializer
    user_type = "business"


class CustomerProfileListView(ProfileListView):
    """List all customer profiles."""

    user_type = "customer"

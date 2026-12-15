from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import RetrieveUpdateAPIView

from auth_app.models import User
from .serializers import ProfileSerializer
from .permissions import IsProfileOwner


class ProfileDetailView(RetrieveUpdateAPIView):
    """Return or update the profile of a single user."""

    queryset = User.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated, IsProfileOwner]
    http_method_names = ["get", "patch"]

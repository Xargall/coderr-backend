from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsProfileOwner(BasePermission):
    """Allow reading for everyone, writing only for the profile owner."""

    def has_object_permission(self, request, view, obj):
        """Check that the user may change this profile."""
        if request.method in SAFE_METHODS:
            return True
        return obj == request.user

from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsBusinessOrReadOnly(BasePermission):
    """Allow writing only for business users."""

    def has_permission(self, request, view):
        """Check the user type for write requests."""
        if request.method in SAFE_METHODS:
            return True
        return request.user.type == "business"


class IsOfferOwnerOrReadOnly(BasePermission):
    """Allow writing only for the offer owner."""

    def has_object_permission(self, request, view, obj):
        """Check ownership for write requests."""
        if request.method in SAFE_METHODS:
            return True
        return obj.user == request.user

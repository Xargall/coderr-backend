from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCustomerOnCreate(BasePermission):
    """Allow writing only for customers."""

    def has_permission(self, request, view):
        """Check the user type for write requests."""
        if request.method in SAFE_METHODS:
            return True
        return request.user.type == "customer"


class IsReviewer(BasePermission):
    """Allow access only for the author of the review."""

    def has_object_permission(self, request, view, obj):
        """Check that the user wrote this review."""
        return obj.reviewer_id == request.user.id

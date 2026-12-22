from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCustomerOnCreate(BasePermission):
    """Allow writing only for customers."""

    def has_permission(self, request, view):
        """Check the user type for write requests."""
        return request.method in SAFE_METHODS or request.user.type == "customer"


class IsOrderBusinessUser(BasePermission):
    """Allow access only for the business user of the order."""

    def has_object_permission(self, request, view, obj):
        """Check that the user received this order."""
        return obj.business_user_id == request.user.id
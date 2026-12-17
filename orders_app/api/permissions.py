from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCustomerOnCreate(BasePermission):
    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or request.user.type == "customer"


class IsOrderBusinessUser(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.business_user_id == request.user.id
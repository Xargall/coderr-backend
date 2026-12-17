from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCustomerOnCreate(BasePermission):
    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or request.user.type == "customer"


class IsReviewer(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.reviewer_id == request.user.id

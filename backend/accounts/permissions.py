
from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Allow only Admin users."""

    message = "Only an Admin can perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "ADMIN"
        )


class IsAdminOrAdvisor(BasePermission):
    """Allow Admin and Advisor users."""

    message = "Only Admin or Advisor users can perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ["ADMIN", "ADVISOR"]
        )


class IsTechnician(BasePermission):
    """Allow only Technician users."""

    message = "Only a Technician can perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "TECHNICIAN"
        )


class IsAuthenticatedStaff(BasePermission):
    """Allow authenticated ServiceBay staff."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in [
                "ADMIN",
                "ADVISOR",
                "TECHNICIAN",
            ]
        )

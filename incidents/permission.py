from rest_framework.permissions import BasePermission
from accounts.models import User


MANAGER_ROLES = [
    User.Role.ANALYST,
    User.Role.ADMIN,
]


def is_manager(user):
    """
    Si el usuario es ANALYST o ADMIN, retorna True.
    Si es EMPLOYEE, retorna False.
    """
    return bool(
        user
        and user.is_authenticated
        and getattr(user, "role", None) in MANAGER_ROLES
    )


class IsAnalystorAdminForUpdate(BasePermission):
    mensaje = "no tiene permisos para realizar esta acción."
    
    def has_permission(self, request, view):
        if view.action in ["partial_update", "update"]:
            return is_manager(request.user)
        return True
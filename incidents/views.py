from rest_framework import mixins, permissions, viewsets

from accounts.models import User

from .models import Incident
from .serializers import IncidentCreateSerializer, IncidentUpdateSerializer, IncidentReadSerializer


class CanManageIncident(permissions.BasePermission):
    """Solo ANALYST y ADMIN pueden modificar (PATCH) incidentes."""

    def has_object_permission(self, request, view, obj):
        if view.action == "partial_update":
            return request.user.role != User.Role.EMPLOYEE
        return True


class IncidentViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticated, IsAnalystorAdminForUpdate, CanManageIncident]
    http_method_names = ["get", "post", "patch", "head", "options"]
    

    def get_queryset(self):
        queryset = Incident.objects.select_related("reporter").order_by("id")
        user = self.request.user
        if user.role == User.Role.EMPLOYEE:
            return queryset.filter(reporter=user)
        return queryset

    def get_serializer_class(self):
        if self.action == "create":
            return IncidentCreateSerializer
        if self.action == "partial_update":
            return IncidentUpdateSerializer
        if self.request.user.role == User.Role.EMPLOYEE:
            return IncidentReadSerializer
        return IncidentCreateSerializer

    def perform_create(self, serializer):
        serializer.save(
            reporter=self.request.user,
            status=Incident.Status.OPEN,
            severity=Incident.Severity.LOW,
            internal_notes="",
        )
from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied

from .models import (
    User, Driver, Route, Message, Occurrence, DriverLocation
)

from .serializers import (
    UserSerializer, DriverSerializer, RouteSerializer,
    MessageSerializer, OccurrenceSerializer, DriverLocationSerializer
)


# =========================
# PERMISSIONS
# =========================
class IsAdminOrStaff(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.user_type in ['ADMIN', 'STAFF']


class IsDriver(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.user_type == 'DRIVER'


# =========================
# USER
# =========================
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]


# =========================
# DRIVER
# =========================
class DriverViewSet(viewsets.ModelViewSet):
    queryset = Driver.objects.select_related('user').all()
    serializer_class = DriverSerializer
    permission_classes = [permissions.IsAuthenticated]


# =========================
# ROUTE
# =========================
class RouteViewSet(viewsets.ModelViewSet):
    serializer_class = RouteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return Route.objects.none()

        queryset = Route.objects.select_related(
            'driver__user',
            'created_by'
        ).prefetch_related(
            'stops',
            'messages',
            'occurrences'
        )

        if user.user_type == 'DRIVER':
            return queryset.filter(driver__user=user)

        return queryset

    def perform_create(self, serializer):
        user = self.request.user

        if not user.is_authenticated:
            raise PermissionDenied("Usuário não autenticado.")

        if user.user_type == 'DRIVER':
            raise PermissionDenied("Motorista não pode criar rotas.")

        serializer.save(created_by=user)

    def perform_update(self, serializer):
        user = self.request.user

        if not user.is_authenticated:
            raise PermissionDenied("Usuário não autenticado.")

        if user.user_type == 'DRIVER':
            raise PermissionDenied("Motorista não pode editar rotas.")

        serializer.save()

    def perform_destroy(self, instance):
        user = self.request.user

        if not user.is_authenticated:
            raise PermissionDenied("Usuário não autenticado.")

        if user.user_type != 'ADMIN':
            raise PermissionDenied("Apenas admin pode deletar rotas.")

        instance.delete()


# =========================
# MESSAGE
# =========================
class MessageViewSet(viewsets.ModelViewSet):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return Message.objects.none()

        queryset = Message.objects.select_related('sender', 'route')

        if user.user_type == 'DRIVER':
            return queryset.filter(route__driver__user=user)

        return queryset

    def perform_create(self, serializer):
        user = self.request.user

        if not user.is_authenticated:
            raise PermissionDenied("Usuário não autenticado.")

        serializer.save(sender=user)


# =========================
# OCCURRENCE
# =========================
class OccurrenceViewSet(viewsets.ModelViewSet):
    serializer_class = OccurrenceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return Occurrence.objects.none()

        queryset = Occurrence.objects.select_related('reported_by', 'route')

        if user.user_type == 'DRIVER':
            return queryset.filter(route__driver__user=user)

        return queryset

    def perform_create(self, serializer):
        user = self.request.user

        if not user.is_authenticated:
            raise PermissionDenied("Usuário não autenticado.")

        serializer.save(reported_by=user)


# =========================
# DRIVER LOCATION
# =========================
class DriverLocationViewSet(viewsets.ModelViewSet):
    serializer_class = DriverLocationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return DriverLocation.objects.none()

        queryset = DriverLocation.objects.select_related('driver__user')

        if user.user_type == 'DRIVER':
            return queryset.filter(driver__user=user)

        return queryset

    def perform_create(self, serializer):
        user = self.request.user

        if not user.is_authenticated:
            raise PermissionDenied("Usuário não autenticado.")

        if user.user_type != 'DRIVER':
            raise PermissionDenied("Apenas motoristas enviam localização.")

        try:
            driver = Driver.objects.get(user=user)
        except Driver.DoesNotExist:
            raise PermissionDenied("Usuário não possui driver associado.")

        serializer.save(driver=driver)
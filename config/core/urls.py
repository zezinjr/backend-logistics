from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .viewsets import (
    UserViewSet,
    DriverViewSet,
    RouteViewSet,
    MessageViewSet,
    OccurrenceViewSet,
    DriverLocationViewSet
)

# JWT
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

router = DefaultRouter()

# =========================
# REGISTRO DAS ROTAS
# =========================
router.register(r'users', UserViewSet, basename='users')
router.register(r'drivers', DriverViewSet, basename='drivers')
router.register(r'routes', RouteViewSet, basename='routes')
router.register(r'messages', MessageViewSet, basename='messages')
router.register(r'occurrences', OccurrenceViewSet, basename='occurrences')
router.register(r'locations', DriverLocationViewSet, basename='locations')


urlpatterns = [
    # =========================
    # API PRINCIPAL
    # =========================
    path('api/', include(router.urls)),

    # =========================
    # AUTH JWT
    # =========================
    path('api/auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
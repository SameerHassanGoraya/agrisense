"""
URL Configuration for Users Module
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from .views import (
    UserViewSet, FarmProfileViewSet, UserNotificationPreferenceViewSet,
    AuditLogViewSet
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'profiles', FarmProfileViewSet, basename='farm-profile')
router.register(r'preferences', UserNotificationPreferenceViewSet, basename='notification-preference')
router.register(r'audit-logs', AuditLogViewSet, basename='audit-log')

urlpatterns = [
    path('', include(router.urls)),
    path('login/', obtain_auth_token, name='api_token_auth'),
]

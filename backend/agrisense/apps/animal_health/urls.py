"""
URL Configuration for Animal Health Module
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    AnimalViewSet, HealthMetricViewSet, HealthAlertViewSet,
    MedicationRecordViewSet, VaccinationRecordViewSet
)

router = DefaultRouter()
router.register(r'animals', AnimalViewSet, basename='animal')
router.register(r'metrics', HealthMetricViewSet, basename='health-metric')
router.register(r'alerts', HealthAlertViewSet, basename='health-alert')
router.register(r'medications', MedicationRecordViewSet, basename='medication')
router.register(r'vaccinations', VaccinationRecordViewSet, basename='vaccination')

urlpatterns = [
    path('', include(router.urls)),
]

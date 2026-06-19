"""
URL Configuration for Environment Module
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    BarnEnvironmentViewSet, EnvironmentalMetricViewSet, EnvironmentalAlertViewSet,
    EnvironmentalOptimizationViewSet, EnergyConsumptionViewSet
)

router = DefaultRouter()
router.register(r'barns', BarnEnvironmentViewSet, basename='barn')
router.register(r'metrics', EnvironmentalMetricViewSet, basename='environmental-metric')
router.register(r'alerts', EnvironmentalAlertViewSet, basename='environmental-alert')
router.register(r'optimization', EnvironmentalOptimizationViewSet, basename='environmental-optimization')
router.register(r'energy', EnergyConsumptionViewSet, basename='energy-consumption')

urlpatterns = [
    path('', include(router.urls)),
]

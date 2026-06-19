"""
URL Configuration for Milk Production Module
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    MilkProductionViewSet, MilkQualityViewSet,
    ProductionTrendViewSet, ProductionForecastViewSet
)

router = DefaultRouter()
router.register(r'production', MilkProductionViewSet, basename='milk-production')
router.register(r'quality', MilkQualityViewSet, basename='milk-quality')
router.register(r'trends', ProductionTrendViewSet, basename='production-trend')
router.register(r'forecast', ProductionForecastViewSet, basename='production-forecast')

urlpatterns = [
    path('', include(router.urls)),
]

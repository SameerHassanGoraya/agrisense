"""
URL Configuration for Feed Optimization Module
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    FeedTypeViewSet, FeedInventoryViewSet, FeedingRecordViewSet,
    FeedConsumptionAnalysisViewSet, FeedForecastViewSet
)

router = DefaultRouter()
router.register(r'types', FeedTypeViewSet, basename='feed-type')
router.register(r'inventory', FeedInventoryViewSet, basename='feed-inventory')
router.register(r'records', FeedingRecordViewSet, basename='feeding-record')
router.register(r'analysis', FeedConsumptionAnalysisViewSet, basename='feed-analysis')
router.register(r'forecast', FeedForecastViewSet, basename='feed-forecast')

urlpatterns = [
    path('', include(router.urls)),
]

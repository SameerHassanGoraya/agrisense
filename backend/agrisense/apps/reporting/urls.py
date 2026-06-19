"""
URL Configuration for Reporting Module
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ReportViewSet, DashboardViewSet, AnalyticsMetricViewSet,
    AlertViewSet, DataExportViewSet
)

router = DefaultRouter()
router.register(r'reports', ReportViewSet, basename='report')
router.register(r'dashboards', DashboardViewSet, basename='dashboard')
router.register(r'metrics', AnalyticsMetricViewSet, basename='analytics-metric')
router.register(r'alerts', AlertViewSet, basename='alert')
router.register(r'exports', DataExportViewSet, basename='data-export')

urlpatterns = [
    path('', include(router.urls)),
]

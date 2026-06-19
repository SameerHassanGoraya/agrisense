"""
URL Configuration for Breeding Module
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    BreedingRecordViewSet, GestationTrackingViewSet,
    CalvingRecordViewSet, BreedingSuggestionViewSet
)

router = DefaultRouter()
router.register(r'records', BreedingRecordViewSet, basename='breeding-record')
router.register(r'gestation', GestationTrackingViewSet, basename='gestation')
router.register(r'calving', CalvingRecordViewSet, basename='calving')
router.register(r'suggestions', BreedingSuggestionViewSet, basename='breeding-suggestion')

urlpatterns = [
    path('', include(router.urls)),
]

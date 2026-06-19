"""
URL Configuration for Financial Module
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ExpenseViewSet, RevenueViewSet, InventoryViewSet,
    InventoryTransactionViewSet, FinancialReportViewSet
)

router = DefaultRouter()
router.register(r'expenses', ExpenseViewSet, basename='expense')
router.register(r'revenue', RevenueViewSet, basename='revenue')
router.register(r'inventory', InventoryViewSet, basename='inventory')
router.register(r'transactions', InventoryTransactionViewSet, basename='inventory-transaction')
router.register(r'reports', FinancialReportViewSet, basename='financial-report')

urlpatterns = [
    path('', include(router.urls)),
]

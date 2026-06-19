"""
Views for Financial & Inventory Management Module
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Avg, F
from django.utils import timezone
from datetime import timedelta

from .models import (
    Expense,
    Revenue,
    Inventory,
    InventoryTransaction,
    FinancialReport,
)
from .serializers import (
    ExpenseSerializer,
    RevenueSerializer,
    InventorySerializer,
    InventoryTransactionSerializer,
    FinancialReportSerializer,
)


class ExpenseViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing farm expenses.
    
    Supports filtering by category and date range.
    """
    
    queryset = Expense.objects.all()
    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['category', 'expense_date']
    ordering_fields = ['expense_date', 'amount']
    ordering = ['-expense_date']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_category(self, request):
        """Get expenses grouped by category"""
        expenses = Expense.objects.all()
        categories = {}
        
        for exp in expenses:
            cat = exp.get_category_display()
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(exp)
        
        result = []
        for cat, exps in categories.items():
            total = sum(e.amount for e in exps)
            result.append({
                'category': cat,
                'count': len(exps),
                'total': str(total),
                'expenses': ExpenseSerializer(exps, many=True).data
            })
        
        return Response(result)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def period_summary(self, request):
        """Get expense summary for a period"""
        days = int(request.query_params.get('days', 30))
        cutoff_date = timezone.now().date() - timedelta(days=days)
        
        expenses = Expense.objects.filter(expense_date__gte=cutoff_date)
        total = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
        
        serializer = self.get_serializer(expenses, many=True)
        return Response({
            'period_days': days,
            'count': len(expenses),
            'total_amount': str(total),
            'expenses': serializer.data
        })


class RevenueViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing farm revenue.
    
    Supports filtering by source and date range.
    """
    
    queryset = Revenue.objects.all()
    serializer_class = RevenueSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['source', 'revenue_date']
    ordering_fields = ['revenue_date', 'amount']
    ordering = ['-revenue_date']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_source(self, request):
        """Get revenue grouped by source"""
        revenues = Revenue.objects.all()
        sources = {}
        
        for rev in revenues:
            src = rev.get_source_display()
            if src not in sources:
                sources[src] = []
            sources[src].append(rev)
        
        result = []
        for src, revs in sources.items():
            total = sum(r.amount for r in revs)
            result.append({
                'source': src,
                'count': len(revs),
                'total': str(total),
                'revenues': RevenueSerializer(revs, many=True).data
            })
        
        return Response(result)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def period_summary(self, request):
        """Get revenue summary for a period"""
        days = int(request.query_params.get('days', 30))
        cutoff_date = timezone.now().date() - timedelta(days=days)
        
        revenues = Revenue.objects.filter(revenue_date__gte=cutoff_date)
        total = revenues.aggregate(Sum('amount'))['amount__sum'] or 0
        
        serializer = self.get_serializer(revenues, many=True)
        return Response({
            'period_days': days,
            'count': len(revenues),
            'total_amount': str(total),
            'revenues': serializer.data
        })


class InventoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing inventory items.
    
    Provides filtering, search, and reorder alerts.
    """
    
    queryset = Inventory.objects.all()
    serializer_class = InventorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category']
    search_fields = ['item_name', 'description']
    ordering_fields = ['item_name', 'quantity_in_stock']
    ordering = ['item_name']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def low_stock(self, request):
        """Get items that need reordering"""
        low_stock = Inventory.objects.filter(
            quantity_in_stock__lte=F('reorder_level')
        ).order_by('quantity_in_stock')
        
        serializer = self.get_serializer(low_stock, many=True)
        return Response({
            'count': len(low_stock),
            'items': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def expired(self, request):
        """Get expired inventory items"""
        today = timezone.now().date()
        expired = Inventory.objects.filter(
            expiry_date__lt=today
        ).exclude(expiry_date__isnull=True).order_by('expiry_date')
        
        serializer = self.get_serializer(expired, many=True)
        return Response({
            'count': len(expired),
            'items': serializer.data
        })


class InventoryTransactionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for inventory transactions.
    
    Tracks all inventory movements and changes.
    """
    
    queryset = InventoryTransaction.objects.all()
    serializer_class = InventoryTransactionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['inventory_item', 'transaction_type', 'transaction_date']
    ordering_fields = ['transaction_date']
    ordering = ['-transaction_date']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_item(self, request):
        """Get transactions for a specific inventory item"""
        item_id = request.query_params.get('item_id')
        
        if not item_id:
            return Response(
                {'error': 'item_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        transactions = InventoryTransaction.objects.filter(
            inventory_item_id=item_id
        ).order_by('-transaction_date')
        
        serializer = self.get_serializer(transactions, many=True)
        return Response({
            'item_id': item_id,
            'count': len(transactions),
            'transactions': serializer.data
        })


class FinancialReportViewSet(viewsets.ModelViewSet):
    """
    ViewSet for financial reports.
    
    Provides financial analysis and summaries.
    """
    
    queryset = FinancialReport.objects.all()
    serializer_class = FinancialReportSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['period']
    ordering_fields = ['period_end', 'net_income']
    ordering = ['-period_end']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def latest(self, request):
        """Get the latest financial report"""
        report = FinancialReport.objects.order_by('-period_end').first()
        
        if not report:
            return Response(
                {'message': 'No financial reports available'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = self.get_serializer(report)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_period(self, request):
        """Get reports for a specific period type"""
        period = request.query_params.get('period')
        
        if not period:
            return Response(
                {'error': 'period parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reports = FinancialReport.objects.filter(
            period=period
        ).order_by('-period_end')
        
        serializer = self.get_serializer(reports, many=True)
        return Response({
            'period': period,
            'count': len(reports),
            'reports': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def best_performing(self, request):
        """Get best performing reporting periods by ROI"""
        limit = int(request.query_params.get('limit', 5))
        
        reports = FinancialReport.objects.order_by('-roi_percentage')[:limit]
        
        serializer = self.get_serializer(reports, many=True)
        return Response({
            'limit': limit,
            'count': len(reports),
            'reports': serializer.data
        })
        return queryset.order_by('-date')


class InventoryViewSet(viewsets.ModelViewSet):
    """ViewSet for Inventory"""
    queryset = Inventory.objects.all()
    serializer_class = InventorySerializer
    permission_classes = [IsAuthenticated]


class InventoryTransactionViewSet(viewsets.ModelViewSet):
    """ViewSet for Inventory Transactions"""
    queryset = InventoryTransaction.objects.all()
    serializer_class = InventoryTransactionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter by inventory if provided"""
        queryset = super().get_queryset()
        inventory_id = self.request.query_params.get('inventory_id')
        if inventory_id:
            queryset = queryset.filter(inventory_id=inventory_id)
        return queryset.order_by('-date')


class FinancialReportViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Financial Reports"""
    queryset = FinancialReport.objects.all()
    serializer_class = FinancialReportSerializer
    permission_classes = [IsAuthenticated]

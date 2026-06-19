"""
Views for Feed Optimization Module
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import timedelta

from .models import (
    FeedType,
    FeedInventory,
    FeedingRecord,
    FeedConsumptionAnalysis,
    FeedForecast,
)
from .serializers import (
    FeedTypeSerializer,
    FeedInventorySerializer,
    FeedingRecordSerializer,
    FeedConsumptionAnalysisSerializer,
    FeedForecastSerializer,
)


class FeedTypeViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing feed types.
    
    Supports filtering by name and searching across name and description.
    """
    
    queryset = FeedType.objects.all()
    serializer_class = FeedTypeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['unit']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'cost_per_unit', 'created_at']
    ordering = ['-created_at']


class FeedInventoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing feed inventory.
    
    Provides filtering by feed type and custom actions for restocking alerts.
    """
    
    queryset = FeedInventory.objects.all()
    serializer_class = FeedInventorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['feed_type']
    ordering_fields = ['quantity_in_stock', 'updated_at']
    ordering = ['-updated_at']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def low_stock(self, request):
        """Get feed types that are below reorder level"""
        low_stock_items = FeedInventory.objects.filter(
            quantity_in_stock__lte=FeedInventory.reorder_level
        ).values('id', 'feed_type__name', 'quantity_in_stock', 'reorder_level')
        
        return Response({
            'count': len(low_stock_items),
            'items': list(low_stock_items)
        })
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def restock(self, request, pk=None):
        """Record a restocking event"""
        inventory = self.get_object()
        quantity = request.data.get('quantity')
        
        if not quantity or quantity <= 0:
            return Response(
                {'error': 'Valid quantity is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        inventory.quantity_in_stock += float(quantity)
        inventory.last_restocked_date = timezone.now().date()
        inventory.save()
        
        return Response(
            {
                'message': f'Restocked {quantity} units',
                'new_quantity': inventory.quantity_in_stock
            }
        )


class FeedingRecordViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing feeding records.
    
    Supports filtering by animal and date range.
    """
    
    queryset = FeedingRecord.objects.all()
    serializer_class = FeedingRecordSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['animal', 'feed_type']
    ordering_fields = ['feeding_time', 'created_at']
    ordering = ['-feeding_time']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_animal(self, request):
        """Get feeding records for a specific animal"""
        animal_id = request.query_params.get('animal_id')
        
        if not animal_id:
            return Response(
                {'error': 'animal_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        records = FeedingRecord.objects.filter(
            animal__animal_id=animal_id
        ).order_by('-feeding_time')[:30]
        
        serializer = self.get_serializer(records, many=True)
        return Response({
            'animal_id': animal_id,
            'count': len(records),
            'records': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def recent(self, request):
        """Get recent feeding records from last 7 days"""
        days = int(request.query_params.get('days', 7))
        cutoff_date = timezone.now() - timedelta(days=days)
        
        records = FeedingRecord.objects.filter(
            feeding_time__gte=cutoff_date
        ).order_by('-feeding_time')
        
        serializer = self.get_serializer(records, many=True)
        return Response({
            'period_days': days,
            'count': len(records),
            'records': serializer.data
        })


class FeedConsumptionAnalysisViewSet(viewsets.ModelViewSet):
    """
    ViewSet for feed consumption analysis.
    
    Provides filtering by animal and period.
    """
    
    queryset = FeedConsumptionAnalysis.objects.all()
    serializer_class = FeedConsumptionAnalysisSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['animal']
    ordering_fields = ['period_end_date', 'efficiency_score']
    ordering = ['-period_end_date']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_animal(self, request):
        """Get analysis records for a specific animal"""
        animal_id = request.query_params.get('animal_id')
        
        if not animal_id:
            return Response(
                {'error': 'animal_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        analysis = FeedConsumptionAnalysis.objects.filter(
            animal__animal_id=animal_id
        ).order_by('-period_end_date')[:10]
        
        serializer = self.get_serializer(analysis, many=True)
        return Response({
            'animal_id': animal_id,
            'count': len(analysis),
            'analysis': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def low_efficiency(self, request):
        """Get animals with low feed efficiency scores"""
        threshold = float(request.query_params.get('threshold', 60))
        
        low_efficiency = FeedConsumptionAnalysis.objects.filter(
            efficiency_score__lt=threshold
        ).order_by('efficiency_score')
        
        serializer = self.get_serializer(low_efficiency, many=True)
        return Response({
            'threshold': threshold,
            'count': len(low_efficiency),
            'analysis': serializer.data
        })


class FeedForecastViewSet(viewsets.ModelViewSet):
    """
    ViewSet for feed forecasts.
    
    Supports farm-wide and animal-specific forecasts.
    """
    
    queryset = FeedForecast.objects.all()
    serializer_class = FeedForecastSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['farm_wide', 'animal']
    ordering_fields = ['generated_at', 'confidence_level']
    ordering = ['-generated_at']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def farm_forecast(self, request):
        """Get farm-wide feed forecast"""
        forecast = FeedForecast.objects.filter(
            farm_wide=True
        ).order_by('-generated_at').first()
        
        if not forecast:
            return Response(
                {'message': 'No farm-wide forecast available'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = self.get_serializer(forecast)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def animal_forecast(self, request):
        """Get forecast for a specific animal"""
        animal_id = request.query_params.get('animal_id')
        
        if not animal_id:
            return Response(
                {'error': 'animal_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        forecasts = FeedForecast.objects.filter(
            farm_wide=False,
            animal__animal_id=animal_id
        ).order_by('-generated_at')[:5]
        
        serializer = self.get_serializer(forecasts, many=True)
        return Response({
            'animal_id': animal_id,
            'count': len(forecasts),
            'forecasts': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def high_confidence(self, request):
        """Get forecasts with high confidence level"""
        threshold = float(request.query_params.get('threshold', 80))
        
        high_confidence = FeedForecast.objects.filter(
            confidence_level__gte=threshold
        ).order_by('-confidence_level')
        
        serializer = self.get_serializer(high_confidence, many=True)
        return Response({
            'confidence_threshold': threshold,
            'count': len(high_confidence),
            'forecasts': serializer.data
        })

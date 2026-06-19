"""
Views for Milk Production Module
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Avg, Max, Min, Sum
from datetime import timedelta
from django.utils import timezone

from .models import (
    MilkProduction,
    MilkQuality,
    ProductionTrend,
    ProductionForecast,
)
from .serializers import (
    MilkProductionSerializer,
    MilkQualitySerializer,
    ProductionTrendSerializer,
    ProductionForecastSerializer,
)


class MilkProductionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing milk production records.
    
    Supports filtering by animal and date range, with custom actions for analysis.
    """
    
    queryset = MilkProduction.objects.all()
    serializer_class = MilkProductionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['animal', 'production_date']
    ordering_fields = ['production_date', 'total_yield', 'created_at']
    ordering = ['-production_date']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_animal(self, request):
        """Get production records for a specific animal"""
        animal_id = request.query_params.get('animal_id')
        days = int(request.query_params.get('days', 30))
        
        if not animal_id:
            return Response(
                {'error': 'animal_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        cutoff_date = timezone.now().date() - timedelta(days=days)
        records = MilkProduction.objects.filter(
            animal__animal_id=animal_id,
            production_date__gte=cutoff_date
        ).order_by('-production_date')
        
        serializer = self.get_serializer(records, many=True)
        stats = records.aggregate(
            total=Sum('total_yield'),
            average=Avg('total_yield'),
            max=Max('total_yield'),
            min=Min('total_yield')
        )
        
        return Response({
            'animal_id': animal_id,
            'period_days': days,
            'count': len(records),
            'statistics': stats,
            'records': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def today(self, request):
        """Get today's milk production records"""
        today = timezone.now().date()
        records = MilkProduction.objects.filter(
            production_date=today
        ).order_by('-total_yield')
        
        serializer = self.get_serializer(records, many=True)
        total_yield = sum(r.total_yield for r in records)
        
        return Response({
            'date': today,
            'count': len(records),
            'total_yield': total_yield,
            'records': serializer.data
        })
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def add_quality(self, request, pk=None):
        """Add quality metrics to a milk production record"""
        production = self.get_object()
        
        if hasattr(production, 'quality'):
            return Response(
                {'error': 'Quality metrics already exist for this record'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        quality_data = request.data
        quality_data['milk_production'] = production.id
        
        serializer = MilkQualitySerializer(data=quality_data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MilkQualityViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing milk quality records.
    
    Supports filtering by quality grade and grade range.
    """
    
    queryset = MilkQuality.objects.all()
    serializer_class = MilkQualitySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['quality_grade', 'milk_production__animal']
    ordering_fields = ['tested_at', 'quality_grade']
    ordering = ['-tested_at']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def low_quality(self, request):
        """Get low quality milk records"""
        grade_threshold = request.query_params.get('grade', 'B')
        
        low_quality = MilkQuality.objects.filter(
            quality_grade__gt=grade_threshold
        ).order_by('-tested_at')
        
        serializer = self.get_serializer(low_quality, many=True)
        return Response({
            'threshold_grade': grade_threshold,
            'count': len(low_quality),
            'records': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_animal(self, request):
        """Get quality records for a specific animal"""
        animal_id = request.query_params.get('animal_id')
        
        if not animal_id:
            return Response(
                {'error': 'animal_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        records = MilkQuality.objects.filter(
            milk_production__animal__animal_id=animal_id
        ).order_by('-tested_at')
        
        serializer = self.get_serializer(records, many=True)
        return Response({
            'animal_id': animal_id,
            'count': len(records),
            'records': serializer.data
        })


class ProductionTrendViewSet(viewsets.ModelViewSet):
    """
    ViewSet for production trends.
    
    Provides analysis of production patterns over time.
    """
    
    queryset = ProductionTrend.objects.all()
    serializer_class = ProductionTrendSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['animal', 'trend_direction']
    ordering_fields = ['period_end', 'health_impact_score']
    ordering = ['-period_end']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def declining(self, request):
        """Get animals with declining production trends"""
        declining = ProductionTrend.objects.filter(
            trend_direction='decreasing'
        ).order_by('health_impact_score')
        
        serializer = self.get_serializer(declining, many=True)
        return Response({
            'count': len(declining),
            'trends': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def anomalies(self, request):
        """Get trends with detected anomalies"""
        min_anomalies = int(request.query_params.get('min', 1))
        
        anomalies = ProductionTrend.objects.filter(
            anomalies_detected__gte=min_anomalies
        ).order_by('-anomalies_detected')
        
        serializer = self.get_serializer(anomalies, many=True)
        return Response({
            'min_anomalies': min_anomalies,
            'count': len(anomalies),
            'trends': serializer.data
        })


class ProductionForecastViewSet(viewsets.ModelViewSet):
    """
    ViewSet for production forecasts.
    
    Provides animal-specific and farm-level forecasts.
    """
    
    queryset = ProductionForecast.objects.all()
    serializer_class = ProductionForecastSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['animal', 'forecast_period_days']
    ordering_fields = ['forecast_date', 'confidence_level']
    ordering = ['-forecast_date']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_animal(self, request):
        """Get forecasts for a specific animal"""
        animal_id = request.query_params.get('animal_id')
        
        if not animal_id:
            return Response(
                {'error': 'animal_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        forecasts = ProductionForecast.objects.filter(
            animal__animal_id=animal_id
        ).order_by('-forecast_date')[:5]
        
        serializer = self.get_serializer(forecasts, many=True)
        return Response({
            'animal_id': animal_id,
            'count': len(forecasts),
            'forecasts': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def high_confidence(self, request):
        """Get high-confidence forecasts"""
        threshold = float(request.query_params.get('threshold', 80))
        
        high_conf = ProductionForecast.objects.filter(
            confidence_level__gte=threshold
        ).order_by('-confidence_level')
        
        serializer = self.get_serializer(high_conf, many=True)
        return Response({
            'confidence_threshold': threshold,
            'count': len(high_conf),
            'forecasts': serializer.data
        })

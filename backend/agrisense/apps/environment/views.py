"""
Views for Environment Module
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import timedelta

from .models import (
    BarnEnvironment,
    EnvironmentalMetric,
    EnvironmentalAlert,
    EnvironmentalOptimization,
    EnergyConsumption,
)
from .serializers import (
    BarnEnvironmentSerializer,
    EnvironmentalMetricSerializer,
    EnvironmentalAlertSerializer,
    EnvironmentalOptimizationSerializer,
    EnergyConsumptionSerializer,
)


class BarnEnvironmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing barn environments.
    
    Supports filtering by barn name and section.
    """
    
    queryset = BarnEnvironment.objects.all()
    serializer_class = BarnEnvironmentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['barn_name', 'barn_section']
    ordering_fields = ['barn_name', 'capacity']
    ordering = ['barn_name']


class EnvironmentalMetricViewSet(viewsets.ModelViewSet):
    """
    ViewSet for environmental metrics.
    
    Provides access to real-time barn conditions.
    """
    
    queryset = EnvironmentalMetric.objects.all()
    serializer_class = EnvironmentalMetricSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['barn']
    ordering_fields = ['recorded_at', 'temperature', 'humidity']
    ordering = ['-recorded_at']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_barn(self, request):
        """Get metrics for a specific barn"""
        barn_id = request.query_params.get('barn_id')
        limit = int(request.query_params.get('limit', 24))
        
        if not barn_id:
            return Response(
                {'error': 'barn_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        metrics = EnvironmentalMetric.objects.filter(
            barn_id=barn_id
        ).order_by('-recorded_at')[:limit]
        
        serializer = self.get_serializer(metrics, many=True)
        return Response({
            'barn_id': barn_id,
            'count': len(metrics),
            'metrics': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def latest(self, request):
        """Get latest metrics for each barn"""
        barns = BarnEnvironment.objects.all()
        result = []
        
        for barn in barns:
            latest = EnvironmentalMetric.objects.filter(
                barn=barn
            ).order_by('-recorded_at').first()
            
            if latest:
                result.append({
                    'barn_id': barn.id,
                    'barn_name': barn.barn_name,
                    'metric': EnvironmentalMetricSerializer(latest).data
                })
        
        return Response({
            'count': len(result),
            'data': result
        })


class EnvironmentalAlertViewSet(viewsets.ModelViewSet):
    """
    ViewSet for environmental alerts.
    
    Manages alerts for abnormal barn conditions.
    """
    
    queryset = EnvironmentalAlert.objects.all()
    serializer_class = EnvironmentalAlertSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['barn', 'severity', 'status']
    ordering_fields = ['triggered_at', 'severity']
    ordering = ['-triggered_at']
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def resolve(self, request, pk=None):
        """Mark an alert as resolved"""
        alert = self.get_object()
        alert.status = 'resolved'
        alert.resolved_at = timezone.now()
        alert.save()
        
        serializer = self.get_serializer(alert)
        return Response({
            'message': 'Alert resolved',
            'data': serializer.data
        })
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def acknowledge(self, request, pk=None):
        """Acknowledge an alert"""
        alert = self.get_object()
        alert.status = 'acknowledged'
        alert.save()
        
        serializer = self.get_serializer(alert)
        return Response({
            'message': 'Alert acknowledged',
            'data': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def active(self, request):
        """Get active alerts"""
        active = EnvironmentalAlert.objects.filter(
            status='active'
        ).order_by('-severity', '-triggered_at')
        
        serializer = self.get_serializer(active, many=True)
        return Response({
            'count': len(active),
            'alerts': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def critical(self, request):
        """Get critical severity alerts"""
        critical = EnvironmentalAlert.objects.filter(
            severity='critical',
            status__in=['active', 'acknowledged']
        ).order_by('-triggered_at')
        
        serializer = self.get_serializer(critical, many=True)
        return Response({
            'count': len(critical),
            'alerts': serializer.data
        })


class EnvironmentalOptimizationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for environmental optimization recommendations.
    
    Provides AI-generated recommendations for barn improvements.
    """
    
    queryset = EnvironmentalOptimization.objects.all()
    serializer_class = EnvironmentalOptimizationSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['barn']
    ordering_fields = ['generated_at']
    ordering = ['-generated_at']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_barn(self, request):
        """Get optimization recommendations for a specific barn"""
        barn_id = request.query_params.get('barn_id')
        
        if not barn_id:
            return Response(
                {'error': 'barn_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        optimizations = EnvironmentalOptimization.objects.filter(
            barn_id=barn_id
        ).order_by('-generated_at')[:5]
        
        serializer = self.get_serializer(optimizations, many=True)
        return Response({
            'barn_id': barn_id,
            'count': len(optimizations),
            'recommendations': serializer.data
        })


class EnergyConsumptionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for energy consumption tracking.
    
    Manages and analyzes energy usage by barn systems.
    """
    
    queryset = EnergyConsumption.objects.all()
    serializer_class = EnergyConsumptionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['barn', 'date']
    ordering_fields = ['date', 'total_energy_kwh', 'cost']
    ordering = ['-date']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_barn_period(self, request):
        """Get energy consumption for barn in period"""
        barn_id = request.query_params.get('barn_id')
        days = int(request.query_params.get('days', 30))
        
        if not barn_id:
            return Response(
                {'error': 'barn_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        cutoff_date = timezone.now().date() - timedelta(days=days)
        records = EnergyConsumption.objects.filter(
            barn_id=barn_id,
            date__gte=cutoff_date
        ).order_by('-date')
        
        serializer = self.get_serializer(records, many=True)
        total_energy = sum(r.total_energy_kwh for r in records)
        total_cost = sum(r.cost for r in records)
        
        return Response({
            'barn_id': barn_id,
            'period_days': days,
            'count': len(records),
            'total_energy_kwh': total_energy,
            'total_cost': str(total_cost),
            'records': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def highest_usage(self, request):
        """Get dates with highest energy usage"""
        limit = int(request.query_params.get('limit', 10))
        
        records = EnergyConsumption.objects.order_by('-total_energy_kwh')[:limit]
        
        serializer = self.get_serializer(records, many=True)
        return Response({
            'limit': limit,
            'count': len(records),
            'records': serializer.data
        })

"""
Views for Animal Health Module - DRF ViewSets
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Animal, HealthMetric, HealthAlert, MedicationRecord, VaccinationRecord
from .serializers import (
    AnimalSerializer, AnimalDetailSerializer, HealthMetricSerializer,
    HealthAlertSerializer, MedicationRecordSerializer, VaccinationRecordSerializer
)


class AnimalViewSet(viewsets.ModelViewSet):
    """ViewSet for Animal management"""
    queryset = Animal.objects.all().prefetch_related('health_metrics', 'health_alerts')
    serializer_class = AnimalSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        """Return different serializer for detail view"""
        if self.action == 'retrieve':
            return AnimalDetailSerializer
        return AnimalSerializer
    
    def get_queryset(self):
        """Filter active animals by default"""
        queryset = super().get_queryset()
        is_active = self.request.query_params.get('is_active', 'true').lower() == 'true'
        return queryset.filter(is_active=is_active)
    
    @action(detail=True, methods=['get'])
    def health_status(self, request, pk=None):
        """Get current health status of an animal"""
        animal = self.get_object()
        latest_metric = animal.health_metrics.first()
        alerts = animal.health_alerts.filter(status='active')
        
        return Response({
            'animal_id': animal.animal_id,
            'latest_health_metric': HealthMetricSerializer(latest_metric).data if latest_metric else None,
            'active_alerts': HealthAlertSerializer(alerts, many=True).data,
        })


class HealthMetricViewSet(viewsets.ModelViewSet):
    """ViewSet for Health Metrics"""
    queryset = HealthMetric.objects.all()
    serializer_class = HealthMetricSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter by animal_id if provided"""
        queryset = super().get_queryset()
        animal_id = self.request.query_params.get('animal_id')
        if animal_id:
            queryset = queryset.filter(animal__animal_id=animal_id)
        return queryset.order_by('-recorded_at')


class HealthAlertViewSet(viewsets.ModelViewSet):
    """ViewSet for Health Alerts"""
    queryset = HealthAlert.objects.all()
    serializer_class = HealthAlertSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter by status if provided"""
        queryset = super().get_queryset()
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param)
        return queryset.order_by('-triggered_at')
    
    @action(detail=True, methods=['post'])
    def acknowledge(self, request, pk=None):
        """Mark alert as acknowledged"""
        alert = self.get_object()
        alert.status = 'acknowledged'
        alert.acknowledged_at = timezone.now()
        alert.save()
        return Response({'status': 'alert acknowledged'}, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        """Mark alert as resolved"""
        alert = self.get_object()
        alert.status = 'resolved'
        alert.resolved_at = timezone.now()
        alert.save()
        return Response({'status': 'alert resolved'}, status=status.HTTP_200_OK)


class MedicationRecordViewSet(viewsets.ModelViewSet):
    """ViewSet for Medication Records"""
    queryset = MedicationRecord.objects.all()
    serializer_class = MedicationRecordSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter by animal if provided"""
        queryset = super().get_queryset()
        animal_id = self.request.query_params.get('animal_id')
        if animal_id:
            queryset = queryset.filter(animal__animal_id=animal_id)
        return queryset.order_by('-administered_date')


class VaccinationRecordViewSet(viewsets.ModelViewSet):
    """ViewSet for Vaccination Records"""
    queryset = VaccinationRecord.objects.all()
    serializer_class = VaccinationRecordSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter by animal if provided"""
        queryset = super().get_queryset()
        animal_id = self.request.query_params.get('animal_id')
        if animal_id:
            queryset = queryset.filter(animal__animal_id=animal_id)
        return queryset.order_by('-vaccination_date')

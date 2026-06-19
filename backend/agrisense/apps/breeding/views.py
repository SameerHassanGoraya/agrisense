"""
Views for Breeding Module
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import timedelta

from .models import (
    BreedingRecord,
    GestationTracking,
    CalvingRecord,
    BreedingSuggestion,
)
from .serializers import (
    BreedingRecordSerializer,
    GestationTrackingSerializer,
    CalvingRecordSerializer,
    BreedingSuggestionSerializer,
)


class BreedingRecordViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing breeding records.
    
    Supports filtering by status and custom actions for status updates.
    """
    
    queryset = BreedingRecord.objects.all()
    serializer_class = BreedingRecordSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['female_animal', 'male_animal', 'status', 'breeding_method']
    ordering_fields = ['breeding_date', 'expected_calving_date', 'created_at']
    ordering = ['-breeding_date']
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def update_status(self, request, pk=None):
        """Update breeding record status"""
        breeding = self.get_object()
        new_status = request.data.get('status')
        
        valid_statuses = ['planned', 'inseminated', 'confirmed', 'failed']
        if new_status not in valid_statuses:
            return Response(
                {'error': f'Invalid status. Must be one of {valid_statuses}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        breeding.status = new_status
        breeding.save()
        
        serializer = self.get_serializer(breeding)
        return Response({
            'message': f'Status updated to {new_status}',
            'data': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def active(self, request):
        """Get active breeding records (planned or inseminated)"""
        active = BreedingRecord.objects.filter(
            status__in=['planned', 'inseminated']
        ).order_by('-breeding_date')
        
        serializer = self.get_serializer(active, many=True)
        return Response({
            'count': len(active),
            'records': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def overdue(self, request):
        """Get overdue breeding records (expected calving date passed)"""
        today = timezone.now().date()
        overdue = BreedingRecord.objects.filter(
            status='confirmed',
            expected_calving_date__lt=today
        ).order_by('expected_calving_date')
        
        serializer = self.get_serializer(overdue, many=True)
        return Response({
            'count': len(overdue),
            'today': today,
            'records': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_female(self, request):
        """Get breeding records for a specific female animal"""
        animal_id = request.query_params.get('animal_id')
        
        if not animal_id:
            return Response(
                {'error': 'animal_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        records = BreedingRecord.objects.filter(
            female_animal__animal_id=animal_id
        ).order_by('-breeding_date')
        
        serializer = self.get_serializer(records, many=True)
        return Response({
            'female_animal_id': animal_id,
            'count': len(records),
            'records': serializer.data
        })


class GestationTrackingViewSet(viewsets.ModelViewSet):
    """
    ViewSet for gestation tracking.
    
    Provides monitoring and updates on pregnancy progress.
    """
    
    queryset = GestationTracking.objects.all()
    serializer_class = GestationTrackingSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['breeding_record']
    ordering_fields = ['gestation_day', 'last_check_date']
    ordering = ['-last_check_date']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def near_term(self, request):
        """Get gestations near term (day 260+)"""
        near_term = GestationTracking.objects.filter(
            gestation_day__gte=260
        ).order_by('-gestation_day')
        
        serializer = self.get_serializer(near_term, many=True)
        return Response({
            'count': len(near_term),
            'records': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def at_risk(self, request):
        """Get gestations with health concerns"""
        at_risk = GestationTracking.objects.exclude(
            health_status__in=['normal', 'good']
        ).order_by('last_check_date')
        
        serializer = self.get_serializer(at_risk, many=True)
        return Response({
            'count': len(at_risk),
            'records': serializer.data
        })


class CalvingRecordViewSet(viewsets.ModelViewSet):
    """
    ViewSet for calving records.
    
    Manages records of calf births and maternal outcomes.
    """
    
    queryset = CalvingRecord.objects.all()
    serializer_class = CalvingRecordSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['breeding_record', 'delivery_type', 'calf_gender']
    ordering_fields = ['calving_date', 'calf_weight']
    ordering = ['-calving_date']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def recent(self, request):
        """Get recent calving records from last 30 days"""
        cutoff_date = timezone.now().date() - timedelta(days=30)
        records = CalvingRecord.objects.filter(
            calving_date__gte=cutoff_date
        ).order_by('-calving_date')
        
        serializer = self.get_serializer(records, many=True)
        stats = {
            'total': len(records),
            'complications_count': sum(1 for r in records if r.complications),
            'female_count': sum(1 for r in records if r.calf_gender == 'female'),
            'male_count': sum(1 for r in records if r.calf_gender == 'male'),
        }
        
        return Response({
            'period_days': 30,
            'statistics': stats,
            'records': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def with_complications(self, request):
        """Get calving records with complications"""
        with_complications = CalvingRecord.objects.exclude(
            complications=''
        ).exclude(complications__isnull=True).order_by('-calving_date')
        
        serializer = self.get_serializer(with_complications, many=True)
        return Response({
            'count': len(with_complications),
            'records': serializer.data
        })


class BreedingSuggestionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for breeding suggestions.
    
    Provides AI-generated recommendations for optimal breeding.
    """
    
    queryset = BreedingSuggestion.objects.all()
    serializer_class = BreedingSuggestionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['animal']
    ordering_fields = ['success_probability', 'generated_at']
    ordering = ['-generated_at']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_animal(self, request):
        """Get suggestions for a specific animal"""
        animal_id = request.query_params.get('animal_id')
        
        if not animal_id:
            return Response(
                {'error': 'animal_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        suggestions = BreedingSuggestion.objects.filter(
            animal__animal_id=animal_id
        ).order_by('-generated_at')[:5]
        
        serializer = self.get_serializer(suggestions, many=True)
        return Response({
            'animal_id': animal_id,
            'count': len(suggestions),
            'suggestions': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def high_probability(self, request):
        """Get suggestions with high success probability"""
        threshold = float(request.query_params.get('threshold', 75))
        
        high_prob = BreedingSuggestion.objects.filter(
            success_probability__gte=threshold
        ).order_by('-success_probability')
        
        serializer = self.get_serializer(high_prob, many=True)
        return Response({
            'probability_threshold': threshold,
            'count': len(high_prob),
            'suggestions': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def optimal_window_now(self, request):
        """Get animals currently in optimal breeding window"""
        today = timezone.now().date()
        in_window = BreedingSuggestion.objects.filter(
            optimal_breeding_window_start__lte=today,
            optimal_breeding_window_end__gte=today
        ).order_by('-success_probability')
        
        serializer = self.get_serializer(in_window, many=True)
        return Response({
            'today': today,
            'count': len(in_window),
            'suggestions': serializer.data
        })

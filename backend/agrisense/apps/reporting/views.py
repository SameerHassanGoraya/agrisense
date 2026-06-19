"""
Views for Reporting & Analytics Module
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import timedelta

from .models import Report, Dashboard, AnalyticsMetric, Alert, DataExport
from .serializers import (
    ReportSerializer,
    DashboardSerializer,
    AnalyticsMetricSerializer,
    AlertSerializer,
    DataExportSerializer,
)


class ReportViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing farm reports.
    
    Supports filtering by report type and scheduling.
    """
    
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['report_type', 'frequency', 'is_scheduled']
    search_fields = ['title', 'description']
    ordering_fields = ['generation_date', 'title']
    ordering = ['-generation_date']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_type(self, request):
        """Get reports grouped by type"""
        reports = Report.objects.all()
        types = {}
        
        for rep in reports:
            rep_type = rep.get_report_type_display()
            if rep_type not in types:
                types[rep_type] = []
            types[rep_type].append(rep)
        
        result = []
        for rep_type, reps in types.items():
            result.append({
                'type': rep_type,
                'count': len(reps),
                'reports': ReportSerializer(reps, many=True).data
            })
        
        return Response(result)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def scheduled(self, request):
        """Get all scheduled reports"""
        scheduled = Report.objects.filter(is_scheduled=True).order_by('-generation_date')
        
        serializer = self.get_serializer(scheduled, many=True)
        return Response({
            'count': len(scheduled),
            'reports': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def recent(self, request):
        """Get recent reports"""
        days = int(request.query_params.get('days', 7))
        cutoff_date = timezone.now() - timedelta(days=days)
        
        recent = Report.objects.filter(
            generation_date__gte=cutoff_date
        ).order_by('-generation_date')
        
        serializer = self.get_serializer(recent, many=True)
        return Response({
            'period_days': days,
            'count': len(recent),
            'reports': serializer.data
        })


class DashboardViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user dashboards.
    
    Each user can have multiple customizable dashboards.
    """
    
    serializer_class = DashboardSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['layout', 'is_default']
    ordering_fields = ['created_at', 'name']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Return dashboards for current user"""
        return Dashboard.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def default(self, request):
        """Get user's default dashboard"""
        dashboard = Dashboard.objects.filter(
            user=request.user,
            is_default=True
        ).first()
        
        if not dashboard:
            return Response(
                {'message': 'No default dashboard set'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = self.get_serializer(dashboard)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def set_as_default(self, request, pk=None):
        """Set dashboard as user's default"""
        dashboard = self.get_object()
        
        if dashboard.user != request.user:
            return Response(
                {'error': 'You can only set your own dashboards as default'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        Dashboard.objects.filter(user=request.user).update(is_default=False)
        dashboard.is_default = True
        dashboard.save()
        
        serializer = self.get_serializer(dashboard)
        return Response({
            'message': 'Dashboard set as default',
            'dashboard': serializer.data
        })


class AnalyticsMetricViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing analytics metrics.
    
    Provides read-only access to computed metrics.
    """
    
    queryset = AnalyticsMetric.objects.all()
    serializer_class = AnalyticsMetricSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['metric_type', 'metric_name', 'period']
    ordering_fields = ['recorded_date', 'value']
    ordering = ['-recorded_date']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_type(self, request):
        """Get latest metric for each type"""
        metric_types = AnalyticsMetric.objects.values_list('metric_type', flat=True).distinct()
        
        result = []
        for metric_type in metric_types:
            latest = AnalyticsMetric.objects.filter(
                metric_type=metric_type
            ).order_by('-recorded_date').first()
            
            if latest:
                result.append({
                    'type': latest.get_metric_type_display(),
                    'metric': AnalyticsMetricSerializer(latest).data
                })
        
        return Response(result)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def period_range(self, request):
        """Get metrics for a date range"""
        metric_type = request.query_params.get('metric_type')
        days = int(request.query_params.get('days', 30))
        cutoff_date = timezone.now().date() - timedelta(days=days)
        
        if not metric_type:
            return Response(
                {'error': 'metric_type parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        metrics = AnalyticsMetric.objects.filter(
            metric_type=metric_type,
            recorded_date__gte=cutoff_date
        ).order_by('recorded_date')
        
        serializer = self.get_serializer(metrics, many=True)
        return Response({
            'metric_type': metric_type,
            'period_days': days,
            'count': len(metrics),
            'metrics': serializer.data
        })


class AlertViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing system alerts.
    
    Supports alert acknowledgement and resolution.
    """
    
    queryset = Alert.objects.all()
    serializer_class = AlertSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['alert_type', 'status', 'severity']
    ordering_fields = ['triggered_at', 'severity']
    ordering = ['-triggered_at']
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def acknowledge(self, request, pk=None):
        """Acknowledge an alert"""
        alert = self.get_object()
        alert.status = 'acknowledged'
        alert.acknowledged_by = request.user
        alert.acknowledged_at = timezone.now()
        alert.save()
        
        serializer = self.get_serializer(alert)
        return Response({
            'message': 'Alert acknowledged',
            'alert': serializer.data
        })
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def resolve(self, request, pk=None):
        """Resolve an alert"""
        alert = self.get_object()
        alert.status = 'resolved'
        alert.resolved_at = timezone.now()
        alert.save()
        
        serializer = self.get_serializer(alert)
        return Response({
            'message': 'Alert resolved',
            'alert': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def active(self, request):
        """Get all active alerts"""
        active_alerts = Alert.objects.filter(
            status='active'
        ).order_by('-triggered_at')
        
        serializer = self.get_serializer(active_alerts, many=True)
        return Response({
            'count': len(active_alerts),
            'alerts': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def critical(self, request):
        """Get all critical alerts"""
        critical_alerts = Alert.objects.filter(
            severity='critical',
            status__in=['active', 'acknowledged']
        ).order_by('-triggered_at')
        
        serializer = self.get_serializer(critical_alerts, many=True)
        return Response({
            'count': len(critical_alerts),
            'alerts': serializer.data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_type(self, request):
        """Get alerts grouped by type"""
        alerts = Alert.objects.all()
        alert_types = {}
        
        for alert in alerts:
            alert_type = alert.get_alert_type_display()
            if alert_type not in alert_types:
                alert_types[alert_type] = []
            alert_types[alert_type].append(alert)
        
        result = []
        for alert_type, type_alerts in alert_types.items():
            result.append({
                'type': alert_type,
                'count': len(type_alerts),
                'alerts': AlertSerializer(type_alerts, many=True).data
            })
        
        return Response(result)


class DataExportViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing data exports.
    
    Tracks all data exports for compliance and audit purposes.
    """
    
    queryset = DataExport.objects.all()
    serializer_class = DataExportSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['export_type', 'export_format']
    ordering_fields = ['export_date', 'row_count']
    ordering = ['-export_date']
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def by_type(self, request):
        """Get exports grouped by type"""
        exports = DataExport.objects.all()
        export_types = {}
        
        for export in exports:
            export_type = export.export_type
            if export_type not in export_types:
                export_types[export_type] = []
            export_types[export_type].append(export)
        
        result = []
        for export_type, type_exports in export_types.items():
            result.append({
                'type': export_type,
                'count': len(type_exports),
                'exports': DataExportSerializer(type_exports, many=True).data
            })
        
        return Response(result)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def recent(self, request):
        """Get recent exports"""
        days = int(request.query_params.get('days', 7))
        cutoff_date = timezone.now() - timedelta(days=days)
        
        recent = DataExport.objects.filter(
            export_date__gte=cutoff_date
        ).order_by('-export_date')
        
        serializer = self.get_serializer(recent, many=True)
        return Response({
            'period_days': days,
            'count': len(recent),
            'exports': serializer.data
        })

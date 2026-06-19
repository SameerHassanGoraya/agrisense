"""
Serializers for Reporting & Analytics Module
"""

from rest_framework import serializers
from .models import Report, Dashboard, AnalyticsMetric, Alert, DataExport


class ReportSerializer(serializers.ModelSerializer):
    """Serializer for Report model"""
    
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)
    frequency_display = serializers.CharField(source='get_frequency_display', read_only=True)
    
    class Meta:
        model = Report
        fields = [
            'id',
            'title',
            'report_type',
            'report_type_display',
            'description',
            'generated_by',
            'generation_date',
            'start_date',
            'end_date',
            'frequency',
            'frequency_display',
            'is_scheduled',
            'data_summary',
            'recommendations',
            'file_path',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['generation_date', 'created_at', 'updated_at']


class DashboardSerializer(serializers.ModelSerializer):
    """Serializer for Dashboard model"""
    
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = Dashboard
        fields = [
            'id',
            'user',
            'user_email',
            'name',
            'description',
            'widgets',
            'layout',
            'is_default',
            'refresh_interval',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']


class AnalyticsMetricSerializer(serializers.ModelSerializer):
    """Serializer for AnalyticsMetric model"""
    
    metric_type_display = serializers.CharField(source='get_metric_type_display', read_only=True)
    
    class Meta:
        model = AnalyticsMetric
        fields = [
            'id',
            'metric_name',
            'metric_type',
            'metric_type_display',
            'value',
            'unit',
            'period',
            'recorded_date',
            'metadata',
            'created_at',
        ]
        read_only_fields = ['created_at']


class AlertSerializer(serializers.ModelSerializer):
    """Serializer for Alert model"""
    
    alert_type_display = serializers.CharField(source='get_alert_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    acknowledged_by_email = serializers.CharField(
        source='acknowledged_by.email',
        read_only=True,
        allow_null=True
    )
    
    class Meta:
        model = Alert
        fields = [
            'id',
            'alert_type',
            'alert_type_display',
            'title',
            'message',
            'status',
            'status_display',
            'severity',
            'severity_display',
            'related_entity_type',
            'related_entity_id',
            'triggered_at',
            'acknowledged_at',
            'resolved_at',
            'acknowledged_by',
            'acknowledged_by_email',
            'created_at',
        ]
        read_only_fields = ['triggered_at', 'created_at']


class DataExportSerializer(serializers.ModelSerializer):
    """Serializer for DataExport model"""
    
    export_format_display = serializers.CharField(source='get_export_format_display', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True, allow_null=True)
    
    class Meta:
        model = DataExport
        fields = [
            'id',
            'user',
            'user_email',
            'export_type',
            'export_format',
            'export_format_display',
            'start_date',
            'end_date',
            'file_path',
            'row_count',
            'file_size',
            'export_date',
            'expires_at',
            'created_at',
        ]
        read_only_fields = ['export_date', 'created_at']

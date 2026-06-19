"""
Reporting & Analytics Module Models
"""

from django.db import models
from django.utils import timezone


class Report(models.Model):
    """Generated reports for farm analytics"""
    REPORT_TYPE_CHOICES = [
        ('health_summary', 'Health Summary'),
        ('production_analysis', 'Production Analysis'),
        ('financial_summary', 'Financial Summary'),
        ('breeding_analysis', 'Breeding Analysis'),
        ('environmental_analysis', 'Environmental Analysis'),
        ('custom', 'Custom Report'),
    ]
    
    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
        ('on_demand', 'On Demand'),
    ]
    
    title = models.CharField(max_length=200)
    report_type = models.CharField(max_length=30, choices=REPORT_TYPE_CHOICES)
    description = models.TextField(blank=True)
    generated_by = models.CharField(max_length=100)  # email or username
    generation_date = models.DateTimeField(auto_now_add=True)
    start_date = models.DateField()
    end_date = models.DateField()
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES, default='on_demand')
    is_scheduled = models.BooleanField(default=False)
    data_summary = models.JSONField(default=dict)  # Key metrics in JSON format
    recommendations = models.JSONField(default=list)  # Array of recommendations
    file_path = models.FileField(upload_to='reports/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-generation_date']
        indexes = [
            models.Index(fields=['report_type', '-generation_date']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.generation_date.date()}"


class Dashboard(models.Model):
    """Customizable dashboards for different users"""
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='dashboards')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    widgets = models.JSONField(default=list)  # List of widget configurations
    layout = models.CharField(max_length=20, default='grid')  # grid, list, etc.
    is_default = models.BooleanField(default=False)
    refresh_interval = models.IntegerField(default=30)  # seconds
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.user.email}"


class AnalyticsMetric(models.Model):
    """Key metrics for analytics"""
    METRIC_TYPES = [
        ('animal_health', 'Animal Health'),
        ('milk_production', 'Milk Production'),
        ('feed_efficiency', 'Feed Efficiency'),
        ('reproduction', 'Reproduction'),
        ('financial', 'Financial'),
        ('environmental', 'Environmental'),
    ]
    
    metric_name = models.CharField(max_length=100)
    metric_type = models.CharField(max_length=20, choices=METRIC_TYPES)
    value = models.FloatField()
    unit = models.CharField(max_length=50)
    period = models.CharField(max_length=20)  # daily, weekly, monthly, etc.
    recorded_date = models.DateField(default=timezone.now)
    metadata = models.JSONField(default=dict)  # Additional data
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-recorded_date']
        indexes = [
            models.Index(fields=['metric_type', '-recorded_date']),
            models.Index(fields=['metric_name', '-recorded_date']),
        ]
    
    def __str__(self):
        return f"{self.metric_name}: {self.value} {self.unit}"


class Alert(models.Model):
    """System-wide alerts and notifications"""
    ALERT_TYPE_CHOICES = [
        ('health', 'Health Alert'),
        ('production', 'Production Alert'),
        ('financial', 'Financial Alert'),
        ('environmental', 'Environmental Alert'),
        ('system', 'System Alert'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('acknowledged', 'Acknowledged'),
        ('resolved', 'Resolved'),
        ('ignored', 'Ignored'),
    ]
    
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPE_CHOICES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    severity = models.CharField(max_length=10, choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ])
    related_entity_type = models.CharField(max_length=50, blank=True)  # Animal, Feed, etc.
    related_entity_id = models.CharField(max_length=100, blank=True)
    triggered_at = models.DateTimeField(auto_now_add=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    acknowledged_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-triggered_at']
        indexes = [
            models.Index(fields=['alert_type', '-triggered_at']),
            models.Index(fields=['status', '-triggered_at']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.severity})"


class DataExport(models.Model):
    """Track exported data for compliance"""
    EXPORT_FORMAT_CHOICES = [
        ('csv', 'CSV'),
        ('excel', 'Excel'),
        ('json', 'JSON'),
        ('pdf', 'PDF'),
    ]
    
    user = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True, related_name='data_exports')
    export_type = models.CharField(max_length=50)  # Animals, Production, Financial, etc.
    export_format = models.CharField(max_length=10, choices=EXPORT_FORMAT_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    file_path = models.FileField(upload_to='exports/')
    row_count = models.IntegerField()
    file_size = models.BigIntegerField()  # in bytes
    export_date = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()  # When the export file will be deleted
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-export_date']
    
    def __str__(self):
        return f"{self.export_type} Export - {self.export_date.date()}"

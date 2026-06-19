"""
Environment Monitoring Module Models
"""

from django.db import models
from django.utils import timezone

class BarnEnvironment(models.Model):
    """Tracks barn environmental conditions"""
    barn_name = models.CharField(max_length=100)
    barn_section = models.CharField(max_length=100, blank=True)  # Section A, B, C, etc.
    description = models.TextField(blank=True)
    capacity = models.IntegerField()  # max animals
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.barn_name


class EnvironmentalMetric(models.Model):
    """Real-time environmental monitoring data"""
    barn = models.ForeignKey(BarnEnvironment, on_delete=models.CASCADE, related_name='metrics')
    temperature = models.FloatField()  # in Celsius
    humidity = models.FloatField()  # percentage
    air_quality_co2 = models.FloatField()  # ppm
    air_quality_ammonia = models.FloatField()  # ppm
    air_quality_h2s = models.FloatField()  # ppm
    light_intensity = models.FloatField()  # lux
    ventilation_rate = models.FloatField()  # air changes per hour
    recorded_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-recorded_at']
        indexes = [
            models.Index(fields=['barn', '-recorded_at']),
        ]
    
    def __str__(self):
        return f"Environmental Metric - {self.barn} at {self.recorded_at}"


class EnvironmentalAlert(models.Model):
    """Alerts for abnormal environmental conditions"""
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    barn = models.ForeignKey(BarnEnvironment, on_delete=models.CASCADE, related_name='alerts')
    alert_type = models.CharField(max_length=100)  # e.g., 'High Temperature', 'Poor Air Quality'
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    threshold_value = models.FloatField()
    actual_value = models.FloatField()
    status = models.CharField(max_length=20, default='active')
    triggered_at = models.DateTimeField(default=timezone.now)
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-triggered_at']
    
    def __str__(self):
        return f"{self.alert_type} - {self.barn}"


class EnvironmentalOptimization(models.Model):
    """AI recommendations for optimal barn conditions"""
    barn = models.ForeignKey(BarnEnvironment, on_delete=models.CASCADE, related_name='optimizations')
    current_temperature = models.FloatField()
    optimal_temperature_min = models.FloatField()
    optimal_temperature_max = models.FloatField()
    current_humidity = models.FloatField()
    optimal_humidity_min = models.FloatField()
    optimal_humidity_max = models.FloatField()
    ventilation_recommendation = models.CharField(max_length=200)
    lighting_recommendation = models.CharField(max_length=200)
    estimated_impact_on_production = models.CharField(max_length=200)
    generated_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Environmental Optimization - {self.barn}"


class EnergyConsumption(models.Model):
    """Tracks energy usage by barn systems"""
    barn = models.ForeignKey(BarnEnvironment, on_delete=models.CASCADE, related_name='energy_consumption')
    ventilation_system_usage = models.FloatField()  # hours
    cooling_system_usage = models.FloatField()  # hours
    heating_system_usage = models.FloatField()  # hours
    lighting_usage = models.FloatField()  # hours
    total_energy_kwh = models.FloatField()
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date']
    
    def __str__(self):
        return f"Energy - {self.barn} on {self.date}"

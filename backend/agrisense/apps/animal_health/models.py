"""
Animal Health Module Models
Tracks individual animal health metrics and alerts.
"""

from django.db import models
from django.utils import timezone

class Animal(models.Model):
    """Represents a dairy animal"""
    SPECIES_CHOICES = [
        ('cow', 'Cow'),
        ('buffalo', 'Buffalo'),
        ('goat', 'Goat'),
    ]
    
    animal_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    species = models.CharField(max_length=20, choices=SPECIES_CHOICES)
    breed = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    acquired_date = models.DateField(auto_now_add=True)
    weight = models.FloatField()  # in kg
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.animal_id} - {self.name}"


class HealthMetric(models.Model):
    """Stores real-time health metrics for animals"""
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='health_metrics')
    body_temperature = models.FloatField()  # in Celsius
    heart_rate = models.IntegerField()  # in bpm
    respiration_rate = models.IntegerField()  # in breaths per minute
    activity_level = models.IntegerField()  # 0-100 percentage
    rumination_time = models.FloatField()  # in minutes
    milk_production_today = models.FloatField(null=True, blank=True)  # in liters
    recorded_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-recorded_at']
        indexes = [
            models.Index(fields=['animal', '-recorded_at']),
        ]
    
    def __str__(self):
        return f"Health Metric - {self.animal} at {self.recorded_at}"


class HealthAlert(models.Model):
    """Health alerts for abnormal conditions"""
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('acknowledged', 'Acknowledged'),
        ('resolved', 'Resolved'),
    ]
    
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='health_alerts')
    alert_type = models.CharField(max_length=100)  # e.g., 'High Fever', 'Low Activity'
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    message = models.TextField()
    triggered_at = models.DateTimeField(default=timezone.now)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-triggered_at']
    
    def __str__(self):
        return f"{self.alert_type} - {self.animal}"


class MedicationRecord(models.Model):
    """Records of medications given to animals"""
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='medications')
    medication_name = models.CharField(max_length=100)
    dosage = models.CharField(max_length=100)
    administered_date = models.DateField()
    administered_by = models.CharField(max_length=100)
    reason = models.TextField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-administered_date']
    
    def __str__(self):
        return f"{self.medication_name} - {self.animal}"


class VaccinationRecord(models.Model):
    """Records of vaccinations given to animals"""
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='vaccinations')
    vaccine_name = models.CharField(max_length=100)
    vaccination_date = models.DateField()
    next_due_date = models.DateField()
    administered_by = models.CharField(max_length=100)
    batch_number = models.CharField(max_length=100)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-vaccination_date']
    
    def __str__(self):
        return f"{self.vaccine_name} - {self.animal}"

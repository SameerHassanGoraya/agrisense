"""
Breeding & Reproduction Module Models
"""

from django.db import models
from django.utils import timezone

class BreedingRecord(models.Model):
    """Records of breeding events"""
    BREEDING_STATUS = [
        ('planned', 'Planned'),
        ('inseminated', 'Inseminated'),
        ('confirmed', 'Confirmed Pregnant'),
        ('failed', 'Failed'),
    ]
    
    female_animal = models.ForeignKey('animal_health.Animal', on_delete=models.CASCADE, related_name='breeding_as_female')
    male_animal = models.ForeignKey('animal_health.Animal', on_delete=models.SET_NULL, null=True, blank=True, related_name='breeding_as_male')
    breeding_method = models.CharField(max_length=20)  # Natural, AI (Artificial Insemination)
    breeding_date = models.DateField()
    status = models.CharField(max_length=20, choices=BREEDING_STATUS, default='planned')
    expected_calving_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-breeding_date']
    
    def __str__(self):
        return f"Breeding - {self.female_animal} on {self.breeding_date}"


class GestationTracking(models.Model):
    """Tracks gestation progress"""
    breeding_record = models.OneToOneField(BreedingRecord, on_delete=models.CASCADE, related_name='gestation')
    gestation_day = models.IntegerField()
    health_status = models.CharField(max_length=50)
    weight_gain = models.FloatField()  # in kg
    feed_requirements = models.JSONField(default=dict)
    veterinary_notes = models.TextField(blank=True)
    last_check_date = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Gestation - Day {self.gestation_day}"


class CalvingRecord(models.Model):
    """Records of calf birth"""
    CALF_GENDER = [
        ('male', 'Male'),
        ('female', 'Female'),
    ]
    
    DELIVERY_TYPE = [
        ('normal', 'Normal'),
        ('assisted', 'Assisted'),
        ('emergency', 'Emergency C-Section'),
    ]
    
    breeding_record = models.OneToOneField(BreedingRecord, on_delete=models.CASCADE, related_name='calving')
    calving_date = models.DateField()
    calving_time = models.TimeField()
    delivery_type = models.CharField(max_length=20, choices=DELIVERY_TYPE)
    calf_gender = models.CharField(max_length=10, choices=CALF_GENDER)
    calf_weight = models.FloatField()  # in kg
    calf_health_status = models.CharField(max_length=100)
    mother_health_status = models.CharField(max_length=100)
    complications = models.TextField(blank=True)
    veterinarian_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Calving - {self.breeding_record.female_animal} on {self.calving_date}"


class BreedingSuggestion(models.Model):
    """AI-generated breeding suggestions"""
    animal = models.ForeignKey('animal_health.Animal', on_delete=models.CASCADE, related_name='breeding_suggestions')
    suggested_breed_with = models.CharField(max_length=100, null=True, blank=True)
    optimal_breeding_window_start = models.DateField()
    optimal_breeding_window_end = models.DateField()
    success_probability = models.FloatField()  # 0-100
    reasoning = models.TextField()
    generated_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-generated_at']
    
    def __str__(self):
        return f"Breeding Suggestion - {self.animal}"

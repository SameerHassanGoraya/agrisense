"""
Milk Production & Quality Module Models
"""

from django.db import models
from django.utils import timezone

class MilkProduction(models.Model):
    """Daily milk production records"""
    animal = models.ForeignKey('animal_health.Animal', on_delete=models.CASCADE, related_name='milk_production')
    production_date = models.DateField()
    morning_yield = models.FloatField()  # in liters
    afternoon_yield = models.FloatField(default=0)  # in liters
    evening_yield = models.FloatField(default=0)  # in liters
    total_yield = models.FloatField()  # in liters
    recorded_by = models.CharField(max_length=100)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-production_date']
        unique_together = ['animal', 'production_date']
    
    def save(self, *args, **kwargs):
        self.total_yield = self.morning_yield + self.afternoon_yield + self.evening_yield
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.animal} - {self.production_date}: {self.total_yield}L"


class MilkQuality(models.Model):
    """Milk quality analysis records"""
    milk_production = models.OneToOneField(MilkProduction, on_delete=models.CASCADE, related_name='quality')
    fat_content = models.FloatField()  # percentage
    protein_content = models.FloatField()  # percentage
    lactose_content = models.FloatField()  # percentage
    somatic_cell_count = models.IntegerField()  # cells per mL
    bacteria_count = models.IntegerField()  # CFU/mL
    acidity = models.FloatField()  # °SH
    density = models.FloatField()  # g/cm³
    quality_grade = models.CharField(max_length=10)  # A, B, C, etc.
    tested_at = models.DateTimeField(default=timezone.now)
    tested_by = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-tested_at']
    
    def __str__(self):
        return f"Quality - {self.milk_production}: Grade {self.quality_grade}"


class ProductionTrend(models.Model):
    """Analyzes production trends over time"""
    animal = models.ForeignKey('animal_health.Animal', on_delete=models.CASCADE, related_name='production_trends')
    period_start = models.DateField()
    period_end = models.DateField()
    average_daily_production = models.FloatField()
    peak_production = models.FloatField()
    lowest_production = models.FloatField()
    trend_direction = models.CharField(max_length=20)  # increasing, decreasing, stable
    anomalies_detected = models.IntegerField(default=0)
    health_impact_score = models.FloatField()  # -100 to 100
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Production Trend - {self.animal}"


class ProductionForecast(models.Model):
    """AI-generated milk production forecasts"""
    animal = models.ForeignKey('animal_health.Animal', on_delete=models.CASCADE, related_name='production_forecast')
    forecast_date = models.DateField()
    forecast_period_days = models.IntegerField()
    predicted_daily_average = models.FloatField()
    predicted_total = models.FloatField()
    confidence_level = models.FloatField()  # 0-100
    factors_considered = models.JSONField(default=list)
    generated_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-forecast_date']
    
    def __str__(self):
        return f"Production Forecast - {self.animal} ({self.forecast_period_days} days)"

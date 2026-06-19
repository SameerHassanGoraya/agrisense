"""
Feed Optimization Module Models
Manages feed inventory and optimization.
"""

from django.db import models
from django.utils import timezone

class FeedType(models.Model):
    """Different types of feed available"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    unit = models.CharField(max_length=20)  # kg, liter, etc.
    nutritional_value_per_unit = models.JSONField(default=dict)  # protein, carbs, fat, etc.
    cost_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class FeedInventory(models.Model):
    """Tracks feed stock levels"""
    feed_type = models.OneToOneField(FeedType, on_delete=models.CASCADE, related_name='inventory')
    quantity_in_stock = models.FloatField()  # in units specified by FeedType
    reorder_level = models.FloatField()
    reorder_quantity = models.FloatField()
    supplier_name = models.CharField(max_length=100, blank=True)
    last_restocked_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.feed_type.name} - {self.quantity_in_stock} units"


class FeedingRecord(models.Model):
    """Records of feed given to animals"""
    animal = models.ForeignKey('animal_health.Animal', on_delete=models.CASCADE, related_name='feeding_records')
    feed_type = models.ForeignKey(FeedType, on_delete=models.SET_NULL, null=True)
    quantity_given = models.FloatField()  # in units
    feeding_time = models.DateTimeField(default=timezone.now)
    fed_by = models.CharField(max_length=100)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-feeding_time']
    
    def __str__(self):
        return f"Feed - {self.animal}: {self.quantity_given} units"


class FeedConsumptionAnalysis(models.Model):
    """AI analysis of feed consumption patterns"""
    animal = models.ForeignKey('animal_health.Animal', on_delete=models.CASCADE, related_name='feed_analysis')
    period_start_date = models.DateField()
    period_end_date = models.DateField()
    total_feed_consumed = models.FloatField()
    average_daily_consumption = models.FloatField()
    recommended_feed_ratio = models.JSONField(default=dict)
    waste_percentage = models.FloatField()
    efficiency_score = models.FloatField()  # 0-100
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-period_end_date']
    
    def __str__(self):
        return f"Feed Analysis - {self.animal}"


class FeedForecast(models.Model):
    """AI-generated feed requirement forecasts"""
    farm_wide = models.BooleanField(default=False)  # True for farm-level, False for animal-level
    animal = models.ForeignKey('animal_health.Animal', on_delete=models.CASCADE, null=True, blank=True)
    forecast_period_days = models.IntegerField()
    predicted_consumption = models.FloatField()
    confidence_level = models.FloatField()  # 0-100
    recommended_action = models.TextField()
    generated_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-generated_at']
    
    def __str__(self):
        return f"Feed Forecast - {self.forecast_period_days} days"

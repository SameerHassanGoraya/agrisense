"""
Serializers for Milk Production Module
"""

from rest_framework import serializers
from .models import (
    MilkProduction,
    MilkQuality,
    ProductionTrend,
    ProductionForecast,
)


class MilkQualitySerializer(serializers.ModelSerializer):
    """Serializer for MilkQuality model"""
    
    class Meta:
        model = MilkQuality
        fields = [
            'id',
            'milk_production',
            'fat_content',
            'protein_content',
            'lactose_content',
            'somatic_cell_count',
            'bacteria_count',
            'acidity',
            'density',
            'quality_grade',
            'tested_at',
            'tested_by',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class MilkProductionSerializer(serializers.ModelSerializer):
    """Serializer for MilkProduction model with nested MilkQuality"""
    
    animal_id = serializers.CharField(source='animal.animal_id', read_only=True)
    animal_name = serializers.CharField(source='animal.name', read_only=True)
    quality = MilkQualitySerializer(read_only=True)
    
    class Meta:
        model = MilkProduction
        fields = [
            'id',
            'animal',
            'animal_id',
            'animal_name',
            'production_date',
            'morning_yield',
            'afternoon_yield',
            'evening_yield',
            'total_yield',
            'recorded_by',
            'notes',
            'quality',
            'created_at',
        ]
        read_only_fields = ['id', 'total_yield', 'created_at']


class ProductionTrendSerializer(serializers.ModelSerializer):
    """Serializer for ProductionTrend model"""
    
    animal_id = serializers.CharField(source='animal.animal_id', read_only=True)
    animal_name = serializers.CharField(source='animal.name', read_only=True)
    
    class Meta:
        model = ProductionTrend
        fields = [
            'id',
            'animal',
            'animal_id',
            'animal_name',
            'period_start',
            'period_end',
            'average_daily_production',
            'peak_production',
            'lowest_production',
            'trend_direction',
            'anomalies_detected',
            'health_impact_score',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class ProductionForecastSerializer(serializers.ModelSerializer):
    """Serializer for ProductionForecast model"""
    
    animal_id = serializers.CharField(source='animal.animal_id', read_only=True)
    animal_name = serializers.CharField(source='animal.name', read_only=True)
    
    class Meta:
        model = ProductionForecast
        fields = [
            'id',
            'animal',
            'animal_id',
            'animal_name',
            'forecast_date',
            'forecast_period_days',
            'predicted_daily_average',
            'predicted_total',
            'confidence_level',
            'factors_considered',
            'generated_at',
            'created_at',
        ]
        read_only_fields = ['id', 'generated_at', 'created_at']

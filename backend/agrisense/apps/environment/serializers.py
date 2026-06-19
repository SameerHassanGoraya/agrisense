"""
Serializers for Environment Monitoring Module
"""

from rest_framework import serializers
from .models import (
    BarnEnvironment,
    EnvironmentalMetric,
    EnvironmentalAlert,
    EnvironmentalOptimization,
    EnergyConsumption,
)


class BarnEnvironmentSerializer(serializers.ModelSerializer):
    """Serializer for BarnEnvironment model"""
    
    class Meta:
        model = BarnEnvironment
        fields = [
            'id',
            'barn_name',
            'barn_section',
            'description',
            'capacity',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class EnvironmentalMetricSerializer(serializers.ModelSerializer):
    """Serializer for EnvironmentalMetric model"""
    
    barn_name = serializers.CharField(source='barn.barn_name', read_only=True)
    
    class Meta:
        model = EnvironmentalMetric
        fields = [
            'id',
            'barn',
            'barn_name',
            'temperature',
            'humidity',
            'air_quality_co2',
            'air_quality_ammonia',
            'air_quality_h2s',
            'light_intensity',
            'ventilation_rate',
            'recorded_at',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class EnvironmentalAlertSerializer(serializers.ModelSerializer):
    """Serializer for EnvironmentalAlert model"""
    
    barn_name = serializers.CharField(source='barn.barn_name', read_only=True)
    
    class Meta:
        model = EnvironmentalAlert
        fields = [
            'id',
            'barn',
            'barn_name',
            'alert_type',
            'severity',
            'threshold_value',
            'actual_value',
            'status',
            'triggered_at',
            'resolved_at',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class EnvironmentalOptimizationSerializer(serializers.ModelSerializer):
    """Serializer for EnvironmentalOptimization model"""
    
    barn_name = serializers.CharField(source='barn.barn_name', read_only=True)
    
    class Meta:
        model = EnvironmentalOptimization
        fields = [
            'id',
            'barn',
            'barn_name',
            'current_temperature',
            'optimal_temperature_min',
            'optimal_temperature_max',
            'current_humidity',
            'optimal_humidity_min',
            'optimal_humidity_max',
            'ventilation_recommendation',
            'lighting_recommendation',
            'estimated_impact_on_production',
            'generated_at',
            'created_at',
        ]
        read_only_fields = ['id', 'generated_at', 'created_at']


class EnergyConsumptionSerializer(serializers.ModelSerializer):
    """Serializer for EnergyConsumption model"""
    
    barn_name = serializers.CharField(source='barn.barn_name', read_only=True)
    
    class Meta:
        model = EnergyConsumption
        fields = [
            'id',
            'barn',
            'barn_name',
            'ventilation_system_usage',
            'cooling_system_usage',
            'heating_system_usage',
            'lighting_usage',
            'total_energy_kwh',
            'cost',
            'date',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']

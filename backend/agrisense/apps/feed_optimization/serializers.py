"""
Serializers for Feed Optimization Module
"""

from rest_framework import serializers
from .models import (
    FeedType,
    FeedInventory,
    FeedingRecord,
    FeedConsumptionAnalysis,
    FeedForecast,
)


class FeedTypeSerializer(serializers.ModelSerializer):
    """Serializer for FeedType model"""
    
    class Meta:
        model = FeedType
        fields = [
            'id',
            'name',
            'description',
            'unit',
            'nutritional_value_per_unit',
            'cost_per_unit',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class FeedInventorySerializer(serializers.ModelSerializer):
    """Serializer for FeedInventory model with nested FeedType"""
    
    feed_type_detail = FeedTypeSerializer(source='feed_type', read_only=True)
    feed_type = serializers.PrimaryKeyRelatedField(
        queryset=FeedType.objects.all()
    )
    needs_restock = serializers.SerializerMethodField()
    
    def get_needs_restock(self, obj):
        return obj.quantity_in_stock <= obj.reorder_level
    
    class Meta:
        model = FeedInventory
        fields = [
            'id',
            'feed_type',
            'feed_type_detail',
            'quantity_in_stock',
            'reorder_level',
            'reorder_quantity',
            'needs_restock',
            'supplier_name',
            'last_restocked_date',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class FeedingRecordSerializer(serializers.ModelSerializer):
    """Serializer for FeedingRecord model"""
    
    animal_id = serializers.CharField(source='animal.animal_id', read_only=True)
    animal_name = serializers.CharField(source='animal.name', read_only=True)
    feed_type_name = serializers.CharField(source='feed_type.name', read_only=True)
    feed_unit = serializers.CharField(source='feed_type.unit', read_only=True)
    
    class Meta:
        model = FeedingRecord
        fields = [
            'id',
            'animal',
            'animal_id',
            'animal_name',
            'feed_type',
            'feed_type_name',
            'feed_unit',
            'quantity_given',
            'feeding_time',
            'fed_by',
            'notes',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class FeedConsumptionAnalysisSerializer(serializers.ModelSerializer):
    """Serializer for FeedConsumptionAnalysis model"""
    
    animal_id = serializers.CharField(source='animal.animal_id', read_only=True)
    animal_name = serializers.CharField(source='animal.name', read_only=True)
    
    class Meta:
        model = FeedConsumptionAnalysis
        fields = [
            'id',
            'animal',
            'animal_id',
            'animal_name',
            'period_start_date',
            'period_end_date',
            'total_feed_consumed',
            'average_daily_consumption',
            'recommended_feed_ratio',
            'waste_percentage',
            'efficiency_score',
            'notes',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class FeedForecastSerializer(serializers.ModelSerializer):
    """Serializer for FeedForecast model"""
    
    animal_id = serializers.CharField(source='animal.animal_id', read_only=True, required=False)
    animal_name = serializers.CharField(source='animal.name', read_only=True, required=False)
    
    class Meta:
        model = FeedForecast
        fields = [
            'id',
            'farm_wide',
            'animal',
            'animal_id',
            'animal_name',
            'forecast_period_days',
            'predicted_consumption',
            'confidence_level',
            'recommended_action',
            'generated_at',
            'created_at',
        ]
        read_only_fields = ['id', 'generated_at', 'created_at']

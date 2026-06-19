"""
Serializers for Breeding Module
"""

from rest_framework import serializers
from .models import (
    BreedingRecord,
    GestationTracking,
    CalvingRecord,
    BreedingSuggestion,
)


class GestationTrackingSerializer(serializers.ModelSerializer):
    """Serializer for GestationTracking model"""
    
    class Meta:
        model = GestationTracking
        fields = [
            'id',
            'breeding_record',
            'gestation_day',
            'health_status',
            'weight_gain',
            'feed_requirements',
            'veterinary_notes',
            'last_check_date',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class CalvingRecordSerializer(serializers.ModelSerializer):
    """Serializer for CalvingRecord model"""
    
    breeding_record_id = serializers.IntegerField(source='breeding_record.id', read_only=True)
    
    class Meta:
        model = CalvingRecord
        fields = [
            'id',
            'breeding_record',
            'breeding_record_id',
            'calving_date',
            'calving_time',
            'delivery_type',
            'calf_gender',
            'calf_weight',
            'calf_health_status',
            'mother_health_status',
            'complications',
            'veterinarian_notes',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class BreedingRecordSerializer(serializers.ModelSerializer):
    """Serializer for BreedingRecord model with nested relations"""
    
    female_animal_id = serializers.CharField(source='female_animal.animal_id', read_only=True)
    female_animal_name = serializers.CharField(source='female_animal.name', read_only=True)
    male_animal_id = serializers.CharField(source='male_animal.animal_id', read_only=True, required=False)
    male_animal_name = serializers.CharField(source='male_animal.name', read_only=True, required=False)
    gestation = GestationTrackingSerializer(read_only=True)
    calving = CalvingRecordSerializer(read_only=True)
    
    class Meta:
        model = BreedingRecord
        fields = [
            'id',
            'female_animal',
            'female_animal_id',
            'female_animal_name',
            'male_animal',
            'male_animal_id',
            'male_animal_name',
            'breeding_method',
            'breeding_date',
            'status',
            'expected_calving_date',
            'notes',
            'gestation',
            'calving',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class BreedingSuggestionSerializer(serializers.ModelSerializer):
    """Serializer for BreedingSuggestion model"""
    
    animal_id = serializers.CharField(source='animal.animal_id', read_only=True)
    animal_name = serializers.CharField(source='animal.name', read_only=True)
    
    class Meta:
        model = BreedingSuggestion
        fields = [
            'id',
            'animal',
            'animal_id',
            'animal_name',
            'suggested_breed_with',
            'optimal_breeding_window_start',
            'optimal_breeding_window_end',
            'success_probability',
            'reasoning',
            'generated_at',
            'created_at',
        ]
        read_only_fields = ['id', 'generated_at', 'created_at']

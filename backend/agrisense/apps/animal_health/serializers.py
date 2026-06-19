"""
Serializers for Animal Health Module - DRF Serializers
"""

from rest_framework import serializers
from .models import Animal, HealthMetric, HealthAlert, MedicationRecord, VaccinationRecord

class AnimalSerializer(serializers.ModelSerializer):
    """Serializer for Animal model"""
    class Meta:
        model = Animal
        fields = ['id', 'animal_id', 'name', 'species', 'breed', 'date_of_birth', 
                  'weight', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class HealthMetricSerializer(serializers.ModelSerializer):
    """Serializer for HealthMetric model"""
    animal_name = serializers.CharField(source='animal.name', read_only=True)
    
    class Meta:
        model = HealthMetric
        fields = ['id', 'animal', 'animal_name', 'body_temperature', 'heart_rate', 
                  'respiration_rate', 'activity_level', 'rumination_time', 
                  'milk_production_today', 'recorded_at', 'created_at']
        read_only_fields = ['created_at']


class HealthAlertSerializer(serializers.ModelSerializer):
    """Serializer for HealthAlert model"""
    animal_name = serializers.CharField(source='animal.name', read_only=True)
    
    class Meta:
        model = HealthAlert
        fields = ['id', 'animal', 'animal_name', 'alert_type', 'severity', 'status', 
                  'message', 'triggered_at', 'acknowledged_at', 'resolved_at', 'created_at']
        read_only_fields = ['triggered_at', 'created_at']


class MedicationRecordSerializer(serializers.ModelSerializer):
    """Serializer for MedicationRecord model"""
    animal_name = serializers.CharField(source='animal.name', read_only=True)
    
    class Meta:
        model = MedicationRecord
        fields = ['id', 'animal', 'animal_name', 'medication_name', 'dosage',
                  'administered_date', 'administered_by', 'reason', 'notes', 'created_at']
        read_only_fields = ['created_at']


class VaccinationRecordSerializer(serializers.ModelSerializer):
    """Serializer for VaccinationRecord model"""
    animal_name = serializers.CharField(source='animal.name', read_only=True)
    
    class Meta:
        model = VaccinationRecord
        fields = ['id', 'animal', 'animal_name', 'vaccine_name', 'vaccination_date',
                  'next_due_date', 'administered_by', 'batch_number', 'notes', 'created_at']
        read_only_fields = ['created_at']


class AnimalDetailSerializer(AnimalSerializer):
    """Detailed serializer for Animal with related data"""
    health_metrics = HealthMetricSerializer(many=True, read_only=True)
    active_alerts = serializers.SerializerMethodField()
    medications = MedicationRecordSerializer(many=True, read_only=True)
    
    def get_active_alerts(self, obj):
        """Get only active alerts for this animal"""
        alerts = obj.health_alerts.filter(status='active')
        return HealthAlertSerializer(alerts, many=True).data

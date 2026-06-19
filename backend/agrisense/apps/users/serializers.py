"""
Serializers for User Management Module
"""

from rest_framework import serializers
from .models import User, FarmProfile, UserNotificationPreference, AuditLog


class FarmProfileSerializer(serializers.ModelSerializer):
    """Serializer for FarmProfile model"""
    class Meta:
        model = FarmProfile
        fields = ['id', 'farm_size_hectares', 'total_animals', 'farm_type',
                  'registration_number', 'bio', 'website', 'established_year',
                  'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class UserNotificationPreferenceSerializer(serializers.ModelSerializer):
    """Serializer for UserNotificationPreference model"""
    class Meta:
        model = UserNotificationPreference
        fields = ['id', 'health_alerts', 'production_alerts', 'financial_alerts',
                  'environmental_alerts', 'email_notifications', 'sms_notifications',
                  'push_notifications', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    farm_profile = FarmProfileSerializer(read_only=True)
    notification_preference = UserNotificationPreferenceSerializer(read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'phone_number',
                  'role', 'farm_name', 'location', 'is_verified', 'is_active',
                  'farm_profile', 'notification_preference', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_verified']
        extra_kwargs = {
            'password': {'write_only': True}
        }


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, required=True)
    password_confirm = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'password', 'password_confirm',
                  'phone_number', 'role', 'farm_name']
    
    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password_confirm'):
            raise serializers.ValidationError("Passwords do not match")
        return attrs
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class AuditLogSerializer(serializers.ModelSerializer):
    """Serializer for AuditLog model"""
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = ['id', 'user', 'user_email', 'action', 'resource_type',
                  'resource_id', 'old_value', 'new_value', 'ip_address',
                  'user_agent', 'timestamp']
        read_only_fields = ['id', 'timestamp']

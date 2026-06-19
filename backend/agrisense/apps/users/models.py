"""
User Management Module Models
"""

from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.translation import gettext_lazy as _


class CustomUserManager(BaseUserManager):
    """Custom user manager for email-based authentication"""
    
    def create_user(self, email, password=None, **extra_fields):
        """Create and save a regular user with the given email and password"""
        if not email:
            raise ValueError(_('The Email field must be set'))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """Create and save a superuser with the given email and password"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True'))
        
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Custom user model for AgriSense"""
    ROLE_CHOICES = [
        ('farm_owner', 'Farm Owner'),
        ('manager', 'Farm Manager'),
        ('veterinarian', 'Veterinarian'),
        ('tech_support', 'Technical Support'),
        ('analyst', 'Data Analyst'),
    ]
    
    email = models.EmailField(_('email address'), unique=True)
    phone_number = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='farm_owner')
    farm_name = models.CharField(max_length=200, blank=True)
    location = models.CharField(max_length=200, blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    objects = CustomUserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.email} - {self.get_role_display()}"


class FarmProfile(models.Model):
    """Extended farm information for users"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='farm_profile')
    farm_size_hectares = models.FloatField(blank=True, null=True)
    total_animals = models.IntegerField(default=0)
    farm_type = models.CharField(max_length=100, blank=True)  # Dairy, Mixed, etc.
    registration_number = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    website = models.URLField(blank=True)
    established_year = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Profile - {self.user.email}"


class UserNotificationPreference(models.Model):
    """User notification preferences"""
    ALERT_LEVEL_CHOICES = [
        ('all', 'All Alerts'),
        ('critical_only', 'Critical Only'),
        ('none', 'None'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='notification_preference')
    health_alerts = models.CharField(max_length=20, choices=ALERT_LEVEL_CHOICES, default='all')
    production_alerts = models.CharField(max_length=20, choices=ALERT_LEVEL_CHOICES, default='all')
    financial_alerts = models.CharField(max_length=20, choices=ALERT_LEVEL_CHOICES, default='critical_only')
    environmental_alerts = models.CharField(max_length=20, choices=ALERT_LEVEL_CHOICES, default='all')
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    push_notifications = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Preferences - {self.user.email}"


class AuditLog(models.Model):
    """Audit log for tracking user actions"""
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    action = models.CharField(max_length=200)
    resource_type = models.CharField(max_length=100)  # Animal, Feed, etc.
    resource_id = models.CharField(max_length=100)
    old_value = models.JSONField(null=True, blank=True)
    new_value = models.JSONField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', '-timestamp']),
            models.Index(fields=['resource_type', 'resource_id']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.action} on {self.timestamp}"

"""
Main URL configuration for AgriSense project.
"""

from django.contrib import admin
from django.urls import path, include
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """API health check endpoint"""
    return Response({
        'status': 'ok',
        'message': 'AgriSense API is running',
    }, status=status.HTTP_200_OK)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', health_check),
    path('api/auth/', include('agrisense.apps.users.urls')),
    path('api/animals/', include('agrisense.apps.animal_health.urls')),
    path('api/feed/', include('agrisense.apps.feed_optimization.urls')),
    path('api/milk/', include('agrisense.apps.milk_production.urls')),
    path('api/breeding/', include('agrisense.apps.breeding.urls')),
    path('api/environment/', include('agrisense.apps.environment.urls')),
    path('api/financial/', include('agrisense.apps.financial.urls')),
    path('api/reports/', include('agrisense.apps.reporting.urls')),
]

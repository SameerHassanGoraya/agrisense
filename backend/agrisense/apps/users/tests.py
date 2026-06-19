from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from agrisense.apps.users.models import User

class UserAuthTests(APITestCase):
    """Test suite for User Registration and Login API"""

    def setUp(self):
        self.register_url = '/api/auth/users/register/'
        self.login_url = '/api/auth/users/login/'
        self.user_data = {
            'email': 'testuser@example.com',
            'first_name': 'Test',
            'last_name': 'User',
            'password': 'testpassword123',
            'password_confirm': 'testpassword123',
            'role': 'farm_owner',
            'farm_name': 'Test Dairy Farm'
        }

    def test_user_registration(self):
        """Ensure we can register a new user"""
        response = self.client.post(self.register_url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(User.objects.get().email, 'testuser@example.com')

    def test_user_login(self):
        """Ensure we can login with registered credentials"""
        # Register user first
        self.client.post(self.register_url, self.user_data, format='json')
        
        # Login request
        login_data = {
            'email': 'testuser@example.com',
            'password': 'testpassword123'
        }
        response = self.client.post(self.login_url, login_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)
        self.assertEqual(response.data['user']['email'], 'testuser@example.com')
        self.assertEqual(response.data['user']['role'], 'farm_owner')

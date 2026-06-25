from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import PrivacySettings

class PrivacySettingsTests(TestCase):
    def setUp(self):
        self.username = "testuser"
        self.password = "securepassword123"
        self.user = User.objects.create_user(username=self.username, password=self.password)
        self.client = Client()

    def test_new_user_gets_correct_default_settings(self):
        """
        Verify that a new user gets a PrivacySettings object automatically created
        via signals, containing correct default settings.
        """
        # The user created in setUp should have a PrivacySettings profile automatically
        settings = self.user.privacy_settings
        self.assertIsNotNone(settings)
        self.assertTrue(settings.public_profile)
        self.assertFalse(settings.show_email)
        self.assertTrue(settings.show_org)
        self.assertTrue(settings.online_status)
        self.assertTrue(settings.activity_feed)
        self.assertTrue(settings.read_receipts)
        self.assertTrue(settings.analytics)
        self.assertTrue(settings.data_export)
        self.assertFalse(settings.third_party_read)
        self.assertFalse(settings.ghost_mode)
        self.assertEqual(settings.who_can_message, 'members')
        self.assertEqual(settings.data_retention, '90')

    def test_unauthenticated_user_redirected_to_login(self):
        """
        Verify that unauthenticated users are redirected to the login page.
        """
        response = self.client.get(reverse('privacy_settings'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_save_valid_settings_persists_to_db(self):
        """
        Verify that posting valid settings successfully persists them.
        """
        self.client.login(username=self.username, password=self.password)
        post_data = {
            'who_can_message': 'everyone',
            'data_retention': '180',
            'show_email': 'on',
            'third_party_read': 'on',
            'ghost_mode': 'on',
            # public_profile is left unchecked
        }
        response = self.client.post(reverse('privacy_settings'), post_data)
        # Should redirect back to settings page
        self.assertEqual(response.status_code, 302)
        
        # Reload settings from DB
        settings = PrivacySettings.objects.get(user=self.user)
        self.assertEqual(settings.who_can_message, 'everyone')
        self.assertEqual(settings.data_retention, '180')
        self.assertTrue(settings.show_email)
        self.assertTrue(settings.third_party_read)
        self.assertTrue(settings.ghost_mode)
        self.assertFalse(settings.public_profile)

    def test_invalid_enum_values_are_rejected(self):
        """
        Verify that posting invalid choice values returns a Bad Request response
        and does not modify settings in the database.
        """
        self.client.login(username=self.username, password=self.password)
        
        # Invalid who_can_message choice
        post_data = {
            'who_can_message': 'unauthorized_sender',
            'data_retention': '90',
        }
        response = self.client.post(reverse('privacy_settings'), post_data)
        self.assertEqual(response.status_code, 400)
        
        # Invalid data_retention choice
        post_data = {
            'who_can_message': 'members',
            'data_retention': '3000',
        }
        response = self.client.post(reverse('privacy_settings'), post_data)
        self.assertEqual(response.status_code, 400)

        # Confirm DB settings remained unchanged
        settings = PrivacySettings.objects.get(user=self.user)
        self.assertEqual(settings.who_can_message, 'members')
        self.assertEqual(settings.data_retention, '90')

    def test_reset_to_defaults_restores_all_fields(self):
        """
        Verify that sending a reset POST restores all settings back to default values.
        """
        self.client.login(username=self.username, password=self.password)
        
        # Update settings to custom non-default values first
        settings = self.user.privacy_settings
        settings.public_profile = False
        settings.show_email = True
        settings.who_can_message = 'nobody'
        settings.data_retention = '365'
        settings.save()

        # Submit POST containing 'reset'
        response = self.client.post(reverse('privacy_settings'), {'reset': 'true'})
        self.assertEqual(response.status_code, 302)

        # Reload from DB and verify defaults are restored
        settings.refresh_from_db()
        self.assertTrue(settings.public_profile)
        self.assertFalse(settings.show_email)
        self.assertTrue(settings.show_org)
        self.assertTrue(settings.online_status)
        self.assertTrue(settings.activity_feed)
        self.assertTrue(settings.read_receipts)
        self.assertTrue(settings.analytics)
        self.assertTrue(settings.data_export)
        self.assertFalse(settings.third_party_read)
        self.assertFalse(settings.ghost_mode)
        self.assertEqual(settings.who_can_message, 'members')
        self.assertEqual(settings.data_retention, '90')

    def test_user_registration_creates_privacy_settings(self):
        """
        Verify that registering a new user via the registration view
        successfully creates a new user, logs them in, and automatically
        generates default privacy settings.
        """
        self.assertFalse(User.objects.filter(username="newregistereduser").exists())
        
        post_data = {
            'username': 'newregistereduser',
            'password1': 'newsecurepassword123',
            'password2': 'newsecurepassword123',
        }
        response = self.client.post(reverse('register'), post_data)
        self.assertEqual(response.status_code, 302)
        
        # Verify user is created
        self.assertTrue(User.objects.filter(username="newregistereduser").exists())
        new_user = User.objects.get(username="newregistereduser")
        
        # Verify default privacy settings were created via signal
        settings = new_user.privacy_settings
        self.assertIsNotNone(settings)
        self.assertTrue(settings.public_profile)
        self.assertEqual(settings.who_can_message, 'members')


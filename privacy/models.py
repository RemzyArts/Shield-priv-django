from django.db import models
from django.contrib.auth.models import User

class PrivacySettings(models.Model):
    MESSAGE_CHOICES = [
        ('everyone', 'Everyone'),
        ('members', 'Members'),
        ('nobody', 'Nobody'),
    ]
    RETENTION_CHOICES = [
        ('30', '30 Days'),
        ('90', '90 Days'),
        ('180', '180 Days'),
        ('365', '365 Days'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='privacy_settings')
    
    # Boolean fields with sensible defaults
    public_profile = models.BooleanField(default=True)
    show_email = models.BooleanField(default=False)
    show_org = models.BooleanField(default=True)
    online_status = models.BooleanField(default=True)
    activity_feed = models.BooleanField(default=True)
    read_receipts = models.BooleanField(default=True)
    analytics = models.BooleanField(default=True)
    data_export = models.BooleanField(default=True)
    third_party_read = models.BooleanField(default=False)
    ghost_mode = models.BooleanField(default=False)
    
    # Choice fields
    who_can_message = models.CharField(
        max_length=20, 
        choices=MESSAGE_CHOICES, 
        default='members'
    )
    data_retention = models.CharField(
        max_length=10, 
        choices=RETENTION_CHOICES, 
        default='90'
    )
    
    # Tracking
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Privacy Settings"

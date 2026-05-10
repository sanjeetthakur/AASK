"""Signal handlers for account lifecycle events."""

from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import UserProfile


@receiver(post_save, sender=User)
def create_profile_for_new_user(sender, instance, created, **kwargs):
    """Ensure each user starts with a virtual wallet profile."""
    if created:
        UserProfile.objects.create(user=instance)

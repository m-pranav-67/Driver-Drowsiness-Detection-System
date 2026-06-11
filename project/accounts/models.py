from django.db import models
from django.contrib.auth.models import User


# -----------------------
# ORGANIZATION
# -----------------------
class Organization(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


# -----------------------
# USER PROFILE
# -----------------------
class UserProfile(models.Model):
    USER_TYPES = (
        ('admin', 'Admin'),
        ('driver', 'Driver'),
        ('normal', 'Normal User'),
    )

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='userprofile'   # ✅ IMPORTANT (used in queries)
    )

    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPES,
        default='normal'
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='members'   # ✅ useful for admin queries
    )

    shift = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']   # ✅ latest users first

    def __str__(self):
        return f"{self.user.username} ({self.user_type})"
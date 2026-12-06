# apps/staff_management/models.py
from django.db import models
from apps.user_management.models import CustomUser
import re
from django.core.exceptions import ValidationError

def validate_name(value):
    """Validate name contains only letters and spaces"""
    if not value:
        return
    if not re.match(r'^[a-zA-Z\s]+$', value):
        raise ValidationError(
            'Name can only contain letters and spaces. '
            'Numbers and special characters are not allowed.'
        )
    if len(value.strip()) < 2:
        raise ValidationError('Name must be at least 2 characters long.')

class Staff(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'staff'})
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)
    position = models.CharField(max_length=100)
    joining_date = models.DateField()
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.position}"
    
    def clean(self):
        """Validate that user has staff role"""
        # IMPORTANT: Only validate if the user exists (has an ID)
        if self.user_id and hasattr(self, 'user'):
            if self.user.role != 'staff':
                raise ValidationError({'user': 'User must have staff role'})
    
    def save(self, *args, **kwargs):
        # Don't call full_clean for new instances that don't have user yet
        if self.user_id:
            self.full_clean()
        super().save(*args, **kwargs)
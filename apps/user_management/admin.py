from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm
from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .models import CustomUser, StudentProfile
import re

def validate_name(value):
    """Same validation as in models.py."""
    if not value:
        return
    if not re.match(r'^[a-zA-Z\s\-\']+$', value):
        raise ValidationError(
            'Name can only contain letters, spaces, hyphens, and apostrophes. '
            'Numbers and special characters are not allowed.'
        )
    if len(value.strip()) < 2:
        raise ValidationError('Name must be at least 2 characters long.')

class CustomUserCreationForm(UserCreationForm):
    """Simplified user creation form for admin with name validation."""
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'role')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make email optional
        self.fields['email'].required = False
        
        # Limit role choices for admin panel
        self.fields['role'].choices = [
            ('staff', 'Staff'),
            ('admin', 'Admin'),
            ('student', 'Student'),
        ]
    
    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')
        validate_name(first_name)
        return first_name
    
    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')
        validate_name(last_name)
        return last_name
    
    def save(self, commit=True):
        user = super().save(commit=False)
        # Set staff status based on role
        if user.role in ['staff', 'admin']:
            user.is_staff = True
            if user.role == 'admin':
                user.is_superuser = True
        else:
            user.is_staff = False
            user.is_superuser = False
        
        if commit:
            user.save()
            
            # Create student profile if role is student
            if user.role == 'student':
                StudentProfile.objects.create(user=user)
        
        return user

class CustomUserChangeForm(forms.ModelForm):
    """Form for editing existing users with name validation."""
    class Meta:
        model = CustomUser
        fields = '__all__'
    
    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')
        validate_name(first_name)
        return first_name
    
    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')
        validate_name(last_name)
        return last_name

class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    
    # Simplified list display
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_active')
    list_filter = ('role', 'is_active', 'is_staff')
    
    # Simplified fieldsets for viewing
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'email', 'phone')}),
        (_('Role'), {'fields': ('role',)}),
        (_('Permissions'), {'fields': ('is_active', 'is_staff', 'is_superuser')}),
    )
    
    # Very simplified add fieldsets - only essential fields
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'first_name', 'last_name', 'role', 'password1', 'password2'),
        }),
    )
    
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('username',)
    
    # Remove unnecessary fields from admin
    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        # Remove fields we don't want in admin
        if 'date_joined' in form.base_fields:
            form.base_fields['date_joined'].disabled = True
        if 'last_login' in form.base_fields:
            form.base_fields['last_login'].disabled = True
        return form

class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'enrollment_number', 'department', 'semester')
    list_filter = ('department', 'semester')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'enrollment_number')
    readonly_fields = ('enrollment_number', 'user')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'enrollment_number')
        }),
        ('Academic Information', {
            'fields': ('department', 'semester')
        }),
        ('Parent/Guardian Information', {
            'fields': ('father_name', 'mother_name', 'guardian_phone')
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Only show students
        return qs.filter(user__role='student')

# Register models
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(StudentProfile, StudentProfileAdmin)

# Optional: Customize admin site header
admin.site.site_header = 'CampusCare Administration'
admin.site.site_title = 'CampusCare Admin'
admin.site.index_title = 'Welcome to CampusCare Admin'
# apps/staff_management/forms.py
from django import forms
from django.contrib.auth import get_user_model
from .models import Staff

User = get_user_model()

class StaffUserForm(forms.ModelForm):
    """Form for creating/editing staff user accounts"""
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=True,  # Make required for new staff
        help_text="Required for new staff members"
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=True,
        label="Confirm Password"
    )
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get('password')
        
        if password:
            user.set_password(password)
        
        # Set role to staff
        user.role = 'staff'
        
        if commit:
            user.save()
        
        return user

class StaffForm(forms.ModelForm):
    """Form for creating/editing staff profile"""
    class Meta:
        model = Staff
        fields = ['employee_id', 'department', 'position', 'joining_date']
        widgets = {
            'employee_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., STF001'}),
            'department': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Department name'}),
            'position': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Job position'}),
            'joining_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
    
    def clean_employee_id(self):
        employee_id = self.cleaned_data.get('employee_id')
        if employee_id:
            # Check if employee_id already exists for other staff members
            instance = getattr(self, 'instance', None)
            if instance and instance.pk:
                if Staff.objects.filter(employee_id=employee_id).exclude(pk=instance.pk).exists():
                    raise forms.ValidationError("This employee ID is already in use.")
            else:
                if Staff.objects.filter(employee_id=employee_id).exists():
                    raise forms.ValidationError("This employee ID is already in use.")
        return employee_id
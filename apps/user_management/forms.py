# apps/user_management/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from .models import StudentProfile, AdmissionApplication, AdmissionDocument
import datetime
import re

User = get_user_model()

def validate_name(name):
    """Helper function to validate name contains only allowed characters"""
    if not name:
        return
    
    # Allow letters, spaces, hyphens, apostrophes
    if not re.match(r'^[a-zA-Z\s\-\']+$', name):
        raise ValidationError(
            'Name can only contain letters, spaces, hyphens, and apostrophes. '
            'Numbers and special characters are not allowed.'
        )
    
    # Check if name is too short
    if len(name.strip()) < 2:
        raise ValidationError('Name must be at least 2 characters long.')
    
    return name

class StudentRegistrationForm(UserCreationForm):
    """Registration form for students ONLY"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(
        required=True,
        validators=[validate_name],
        help_text="Only letters, spaces, hyphens, and apostrophes allowed"
    )
    last_name = forms.CharField(
        required=True,
        validators=[validate_name],
        help_text="Only letters, spaces, hyphens, and apostrophes allowed"
    )
    phone = forms.CharField(required=True, max_length=15)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'phone', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove password help text
        for fieldname in ['password1', 'password2']:
            self.fields[fieldname].help_text = None
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('This email is already registered.')
        return email
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        # Basic phone validation
        phone_digits = re.sub(r'\D', '', phone)
        if len(phone_digits) < 10:
            raise ValidationError('Please enter a valid phone number (minimum 10 digits).')
        return phone
    
    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')
        return validate_name(first_name)
    
    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')
        return validate_name(last_name)
    
    def save(self, commit=True):
        user = super().save(commit=False)
        # Force student role
        user.role = 'student'
        user.is_staff = False
        user.is_superuser = False
        
        if commit:
            user.save()
            # Create student profile
            StudentProfile.objects.create(user=user)
        
        return user

class AdminStaffCreationForm(forms.ModelForm):
    """Form for admin to create staff/admin accounts"""
    first_name = forms.CharField(
        required=True,
        validators=[validate_name],
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        help_text="Only letters, spaces, hyphens, and apostrophes allowed"
    )
    last_name = forms.CharField(
        required=True,
        validators=[validate_name],
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        help_text="Only letters, spaces, hyphens, and apostrophes allowed"
    )
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    phone = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        min_length=8,
        help_text='Minimum 8 characters'
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    role = forms.ChoiceField(
        choices=[
            ('staff', 'Staff Member'),
            ('admin', 'Administrator'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'}),
        initial='staff'
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'phone', 'role')
    
    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')
        return validate_name(first_name)
    
    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')
        return validate_name(last_name)
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError('This username is already taken.')
        return username
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('This email is already registered.')
        return email
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        # Remove non-digit characters
        phone_digits = re.sub(r'\D', '', phone)
        if len(phone_digits) < 10:
            raise ValidationError('Please enter a valid phone number (minimum 10 digits).')
        return phone
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don't match")
        
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        
        # Set password
        user.set_password(self.cleaned_data['password1'])
        
        # Set staff/admin permissions based on role
        if self.cleaned_data['role'] == 'staff':
            user.role = 'staff'
            user.is_staff = True
            user.is_superuser = False
        elif self.cleaned_data['role'] == 'admin':
            user.role = 'admin'
            user.is_staff = True
            user.is_superuser = True
        
        user.is_active = True
        
        if commit:
            user.save()
            print(f"=== User Created: {user.username} ===")
            print(f"Role: {user.role}")
            print(f"Is Staff: {user.is_staff}")
            print(f"Is Superuser: {user.is_superuser}")
        
        return user

class CustomUserChangeForm(forms.ModelForm):
    """Form for updating user information"""
    first_name = forms.CharField(
        required=True,
        validators=[validate_name],
        help_text="Only letters, spaces, hyphens, and apostrophes allowed"
    )
    last_name = forms.CharField(
        required=True,
        validators=[validate_name],
        help_text="Only letters, spaces, hyphens, and apostrophes allowed"
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'phone', 
                 'address', 'date_of_birth', 'profile_picture')
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }
    
    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')
        return validate_name(first_name)
    
    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')
        return validate_name(last_name)

class UserUpdateForm(forms.ModelForm):
    """Form for users to update their own profile"""
    first_name = forms.CharField(
        required=True,
        validators=[validate_name],
        help_text="Only letters, spaces, hyphens, and apostrophes allowed"
    )
    last_name = forms.CharField(
        required=True,
        validators=[validate_name],
        help_text="Only letters, spaces, hyphens, and apostrophes allowed"
    )
    
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone', 'address', 'date_of_birth', 'profile_picture')
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }
    
    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')
        return validate_name(first_name)
    
    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')
        return validate_name(last_name)
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.exclude(pk=self.instance.pk).filter(email=email).exists():
            raise ValidationError('This email is already registered.')
        return email

class StudentProfileForm(forms.ModelForm):
    """Form for student profile information"""
    father_name = forms.CharField(
        required=False,
        validators=[validate_name],
        help_text="Only letters, spaces, hyphens, and apostrophes allowed"
    )
    mother_name = forms.CharField(
        required=False,
        validators=[validate_name],
        help_text="Only letters, spaces, hyphens, and apostrophes allowed"
    )
    
    class Meta:
        model = StudentProfile
        fields = ('department', 'semester', 'father_name', 'mother_name', 'guardian_phone')
        widgets = {
            'department': forms.TextInput(attrs={'class': 'form-control'}),
            'semester': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 8}),
            'father_name': forms.TextInput(attrs={'class': 'form-control'}),
            'mother_name': forms.TextInput(attrs={'class': 'form-control'}),
            'guardian_phone': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def clean_father_name(self):
        father_name = self.cleaned_data.get('father_name')
        if father_name:
            return validate_name(father_name)
        return father_name
    
    def clean_mother_name(self):
        mother_name = self.cleaned_data.get('mother_name')
        if mother_name:
            return validate_name(mother_name)
        return mother_name
    
    def clean_guardian_phone(self):
        phone = self.cleaned_data.get('guardian_phone')
        if phone:
            phone_digits = re.sub(r'\D', '', phone)
            if len(phone_digits) < 10:
                raise ValidationError('Please enter a valid phone number (minimum 10 digits).')
        return phone

class AdmissionApplicationForm(forms.ModelForm):
    """Form for admission application"""
    class Meta:
        model = AdmissionApplication
        fields = [
            'course_applied', 
            'preferred_specialization',
            'previous_institution',
            'previous_qualification',
            'total_marks',
            'year_of_passing',
            'marksheet',
            'transfer_certificate',
            'passport_photo',
            'signature'
        ]
        widgets = {
            'year_of_passing': forms.NumberInput(attrs={
                'min': 2000,
                'max': datetime.datetime.now().year,
                'class': 'form-control'
            }),
            'total_marks': forms.NumberInput(attrs={
                'step': '0.01',
                'min': '0',
                'max': '100',
                'class': 'form-control'
            }),
            'course_applied': forms.Select(attrs={'class': 'form-control'}),
            'previous_qualification': forms.Select(choices=[
                ('10th', '10th Standard'),
                ('12th', '12th Standard'),
                ('diploma', 'Diploma'),
                ('bachelor', 'Bachelor Degree'),
                ('master', 'Master Degree'),
                ('other', 'Other'),
            ], attrs={'class': 'form-control'}),
            'previous_institution': forms.TextInput(attrs={'class': 'form-control'}),
            'preferred_specialization': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        for field_name, field in self.fields.items():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'
    
    def clean_year_of_passing(self):
        year = self.cleaned_data.get('year_of_passing')
        current_year = datetime.datetime.now().year
        
        if year < 1950 or year > current_year:
            raise forms.ValidationError(f"Year must be between 1950 and {current_year}")
        return year
    
    def clean_total_marks(self):
        marks = self.cleaned_data.get('total_marks')
        if marks < 0 or marks > 100:
            raise forms.ValidationError("Marks must be between 0 and 100")
        return marks
    
    def clean_previous_institution(self):
        institution = self.cleaned_data.get('previous_institution')
        if institution and len(institution.strip()) < 3:
            raise ValidationError('Please enter a valid institution name.')
        return institution

class AdmissionDocumentForm(forms.ModelForm):
    """Form for admission documents"""
    class Meta:
        model = AdmissionDocument
        fields = ['document_type', 'document_file', 'description']
        widgets = {
            'document_type': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['document_file'].widget.attrs.update({'class': 'form-control'})
        self.fields['description'].required = False
    
    def clean_document_file(self):
        file = self.cleaned_data.get('document_file')
        if file:
            # Check file size (max 5MB)
            if file.size > 5 * 1024 * 1024:
                raise ValidationError('File size cannot exceed 5MB.')
            
            # Check file extension
            allowed_extensions = ['.pdf', '.jpg', '.jpeg', '.png']
            import os
            ext = os.path.splitext(file.name)[1].lower()
            if ext not in allowed_extensions:
                raise ValidationError(f'File type not allowed. Allowed types: {", ".join(allowed_extensions)}')
        
        return file
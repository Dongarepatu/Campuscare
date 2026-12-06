from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.conf import settings
import re

def validate_name(value):
    """Custom validator for name fields."""
    if not value:
        return
    if not re.match(r'^[a-zA-Z\s\-\']+$', value):
        raise ValidationError(
            'Name can only contain letters, spaces, hyphens, and apostrophes. '
            'Numbers and special characters are not allowed.'
        )
    if len(value.strip()) < 2:
        raise ValidationError('Name must be at least 2 characters long.')

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('staff', 'Staff'),
        ('admin', 'Admin'),
    ]
    
    # Override first_name and last_name to add validators
    first_name = models.CharField(
        max_length=150,
        validators=[validate_name],
        help_text="Only letters, spaces, hyphens, and apostrophes allowed"
    )
    last_name = models.CharField(
        max_length=150,
        validators=[validate_name],
        help_text="Only letters, spaces, hyphens, and apostrophes allowed"
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    # ADD THESE NEW METHODS
    def get_actual_role(self):
        """Get the actual role - superusers are always admin"""
        if self.is_superuser:
            return 'admin'
        return self.role
    
    def get_role_display_name(self):
        """Get display name for role"""
        if self.is_superuser:
            return 'Administrator'
        role_map = {
            'admin': 'Administrator',
            'staff': 'Staff',
            'student': 'Student'
        }
        return role_map.get(self.role, 'Student')
    
    def is_admin_user(self):
        """Check if user is admin"""
        return self.is_superuser or self.role == 'admin'
    
    def is_staff_user(self):
        """Check if user is staff"""
        return self.role == 'staff'
    
    def is_student_user(self):
        """Check if user is student"""
        return self.role == 'student' and not self.is_superuser
    
    class Meta:
        ordering = ['-date_joined']


class StudentProfile(models.Model):
    user = models.OneToOneField('CustomUser', on_delete=models.CASCADE, related_name='student_profile')
    enrollment_number = models.CharField(max_length=20, unique=True, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    semester = models.IntegerField(default=1)
    father_name = models.CharField(max_length=100, blank=True, null=True)
    mother_name = models.CharField(max_length=100, blank=True, null=True)
    guardian_phone = models.CharField(max_length=15, blank=True, null=True)
    
    def __str__(self):
        return f"Student Profile: {self.user.username}"
    
    def save(self, *args, **kwargs):
        from django.db import migrations
        
        if not self.enrollment_number and not kwargs.get('migration', False):
            import datetime
            from django.db.models import Max
            
            try:
                year = datetime.datetime.now().strftime('%Y')
                month = datetime.datetime.now().strftime('%m')
                
                last_number = 0
                existing_profiles = StudentProfile.objects.filter(
                    enrollment_number__startswith=f'ENR-{year}-{month}'
                )
                
                for profile in existing_profiles:
                    try:
                        num_part = profile.enrollment_number.split('-')[-1]
                        num = int(num_part)
                        last_number = max(last_number, num)
                    except (ValueError, IndexError):
                        pass
                
                self.enrollment_number = f"ENR-{year}-{month}-{last_number + 1:04d}"
            except Exception as e:
                self.enrollment_number = f"ENR-TEMP-{self.user.id}"
        
        super().save(*args, **kwargs)


class AdmissionApplication(models.Model):
    COURSE_CHOICES = [
        ('btech_cse', 'B.Tech Computer Science'),
        ('btech_mech', 'B.Tech Mechanical'),
        ('btech_civil', 'B.Tech Civil'),
        ('btech_eee', 'B.Tech Electrical'),
        ('mtech_cse', 'M.Tech Computer Science'),
        ('mba', 'MBA'),
        ('bsc', 'B.Sc'),
        ('msc', 'M.Sc'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    student = models.ForeignKey('CustomUser', on_delete=models.CASCADE, related_name='admission_applications')
    application_number = models.CharField(max_length=50, unique=True, blank=True, null=True)
    course_applied = models.CharField(max_length=50, choices=COURSE_CHOICES)
    preferred_specialization = models.CharField(max_length=100, blank=True, null=True)
    previous_institution = models.CharField(max_length=200)
    previous_qualification = models.CharField(max_length=100)
    total_marks = models.DecimalField(max_digits=5, decimal_places=2, help_text="Percentage or CGPA")
    year_of_passing = models.IntegerField()
    marksheet = models.FileField(upload_to='admission_docs/marksheets/', blank=True, null=True)
    transfer_certificate = models.FileField(upload_to='admission_docs/tc/', blank=True, null=True)
    passport_photo = models.ImageField(upload_to='admission_docs/photos/', blank=True, null=True)
    signature = models.ImageField(upload_to='admission_docs/signatures/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    submission_date = models.DateTimeField(null=True, blank=True)
    remarks = models.TextField(blank=True, null=True)
    is_paid = models.BooleanField(default=False)
    payment_receipt = models.FileField(upload_to='admission_payments/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.application_number} - {self.student.username}"
    
    def save(self, *args, **kwargs):
        if not self.application_number:
            import datetime
            year = datetime.datetime.now().strftime('%Y')
            month = datetime.datetime.now().strftime('%m')
            
            from django.db.models import Max
            try:
                last_app = AdmissionApplication.objects.filter(
                    application_number__startswith=f'APP-{year}-{month}'
                ).order_by('-application_number').first()
                
                if last_app and last_app.application_number:
                    try:
                        last_num = int(last_app.application_number.split('-')[-1])
                        new_num = last_num + 1
                    except:
                        new_num = 1
                else:
                    new_num = 1
                    
                self.application_number = f"APP-{year}-{month}-{new_num:05d}"
            except:
                self.application_number = f"APP-TEMP-{self.student.id}"
        
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Admission Application'
        verbose_name_plural = 'Admission Applications'


class AdmissionDocument(models.Model):
    DOCUMENT_TYPES = [
        ('aadhar', 'Aadhar Card'),
        ('pan', 'PAN Card'),
        ('birth_certificate', 'Birth Certificate'),
        ('caste_certificate', 'Caste Certificate'),
        ('income_certificate', 'Income Certificate'),
        ('medical_certificate', 'Medical Certificate'),
        ('other', 'Other Document'),
    ]
    
    admission = models.ForeignKey(AdmissionApplication, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPES)
    document_file = models.FileField(upload_to='admission_documents/')
    description = models.TextField(blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.get_document_type_display()} - {self.admission.application_number}"
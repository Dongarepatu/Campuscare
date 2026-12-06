from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Course(models.Model):
    """Model for available courses"""
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    duration = models.CharField(max_length=50, help_text="e.g., 4 Years, 2 Years")
    seats_available = models.IntegerField()
    description = models.TextField()
    eligibility = models.TextField(help_text="Eligibility criteria")
    fees = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = 'Course'
        verbose_name_plural = 'Courses'
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class AdmissionForm(models.Model):
    """Model for admission applications"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]
    
    # Link to user if logged in
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='admission_forms'
    )
    
    # Personal Information
    student_name = models.CharField(max_length=200, verbose_name="Full Name")
    father_name = models.CharField(max_length=200, verbose_name="Father's Name")
    mother_name = models.CharField(max_length=200, verbose_name="Mother's Name")
    date_of_birth = models.DateField(verbose_name="Date of Birth")
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    
    # Contact Information
    email = models.EmailField(verbose_name="Email Address")
    phone = models.CharField(max_length=15, verbose_name="Phone Number")
    alternate_phone = models.CharField(max_length=15, blank=True, null=True, verbose_name="Alternate Phone")
    address = models.TextField(verbose_name="Current Address")
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    
    # Academic Information
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='applications')
    previous_qualification = models.CharField(max_length=200, verbose_name="Last Qualification")
    board_university = models.CharField(max_length=200, verbose_name="Board/University")
    passing_year = models.IntegerField(verbose_name="Year of Passing")
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2, verbose_name="Marks/Percentage")
    
    # Documents (optional - you can add file fields)
    # photo = models.ImageField(upload_to='admission_photos/', blank=True, null=True)
    # marksheet = models.FileField(upload_to='admission_documents/', blank=True, null=True)
    
    # Application Status
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        verbose_name="Application Status"
    )
    remarks = models.TextField(
        blank=True, 
        null=True,
        verbose_name="Admin Remarks",
        help_text="Internal notes or feedback for the applicant"
    )
    
    # Timestamps
    application_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_applications'
    )
    
    class Meta:
        ordering = ['-application_date']
        verbose_name = 'Admission Application'
        verbose_name_plural = 'Admission Applications'
    
    def __str__(self):
        return f"#{self.id} - {self.student_name} - {self.course.name}"
    
    def get_status_badge_class(self):
        """Return Bootstrap badge class based on status"""
        status_classes = {
            'pending': 'bg-secondary',
            'under_review': 'bg-warning',
            'approved': 'bg-success',
            'rejected': 'bg-danger',
        }
        return status_classes.get(self.status, 'bg-secondary')
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.utils import timezone

# Custom User Model
class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('staff', 'Staff'),
        ('student', 'Student'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    phone = models.CharField(max_length=15, blank=True)
    profile_pic = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.username} ({self.role})"

# Course Model
class Course(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    duration_years = models.IntegerField(default=4)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.code} - {self.name}"

# Student Profile
class StudentProfile(models.Model):
    YEAR_CHOICES = (
        ('1', 'First Year'),
        ('2', 'Second Year'),
        ('3', 'Third Year'),
        ('4', 'Fourth Year'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    roll_number = models.CharField(max_length=20, unique=True)
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True)
    year = models.CharField(max_length=1, choices=YEAR_CHOICES)
    semester = models.IntegerField(default=1)
    admission_date = models.DateField(auto_now_add=True)
    parent_name = models.CharField(max_length=100, blank=True)
    parent_phone = models.CharField(max_length=15, blank=True)
    
    def __str__(self):
        return f"{self.roll_number} - {self.user.get_full_name()}"

# Staff Profile
class StaffProfile(models.Model):
    DESIGNATION_CHOICES = (
        ('professor', 'Professor'),
        ('associate', 'Associate Professor'),
        ('assistant', 'Assistant Professor'),
        ('lecturer', 'Lecturer'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='staff_profile')
    employee_id = models.CharField(max_length=20, unique=True)
    designation = models.CharField(max_length=20, choices=DESIGNATION_CHOICES)
    department = models.CharField(max_length=100)
    qualification = models.CharField(max_length=100, blank=True)
    joining_date = models.DateField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.employee_id} - {self.user.get_full_name()}"

# Admissions
class AdmissionForm(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    previous_marks = models.DecimalField(max_digits=5, decimal_places=2)
    document = models.FileField(upload_to='admission_docs/', validators=[FileExtensionValidator(['pdf', 'jpg', 'png'])])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    applied_date = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.course.code}"

# Library Seats
class LibrarySeat(models.Model):
    seat_number = models.CharField(max_length=10, unique=True)
    floor = models.IntegerField()
    section = models.CharField(max_length=50)
    is_available = models.BooleanField(default=True)
    
    def __str__(self):
        return f"Seat {self.seat_number} - Floor {self.floor}"

# Seat Bookings
class SeatBooking(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    seat = models.ForeignKey(LibrarySeat, on_delete=models.CASCADE)
    booking_date = models.DateField(default=timezone.now)
    time_slot = models.CharField(max_length=20)  # e.g., "09:00-12:00"
    status = models.CharField(max_length=20, choices=[('active', 'Active'), ('completed', 'Completed'), ('cancelled', 'Cancelled')], default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('seat', 'booking_date', 'time_slot')
    
    def __str__(self):
        return f"{self.student.username} - {self.seat.seat_number} on {self.booking_date}"

# Study Notes
class Note(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    year = models.CharField(max_length=1, choices=StudentProfile.YEAR_CHOICES)
    subject = models.CharField(max_length=100)
    file = models.FileField(upload_to='notes/', validators=[FileExtensionValidator(['pdf', 'docx', 'pptx'])])
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    downloads = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.title} - {self.course.code}"

# Attendance
class Attendance(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    subject = models.CharField(max_length=100)
    status = models.CharField(max_length=10, choices=[('present', 'Present'), ('absent', 'Absent'), ('late', 'Late')], default='present')
    marked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        unique_together = ('student', 'date', 'subject')
    
    def __str__(self):
        return f"{self.student.roll_number} - {self.date} - {self.status}"

# Announcements
class Announcement(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    target_role = models.CharField(max_length=10, choices=User.ROLE_CHOICES, blank=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.title
# apps/library/models.py - UPDATED WITH STUDENT INFO
from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid
import json

User = settings.AUTH_USER_MODEL


class LibrarySeat(models.Model):
    SEAT_TYPES = [
        ('SILENT', 'Silent Zone'),
        ('GROUP', 'Group Study'),
        ('COMPUTER', 'Computer Station'),
        ('GENERAL', 'General'),
    ]
    
    seat_number = models.CharField(max_length=10, unique=True)
    seat_type = models.CharField(max_length=10, choices=SEAT_TYPES, default='GENERAL')
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['seat_number']
    
    def __str__(self):
        return f"Seat {self.seat_number} ({self.get_seat_type_display()})"


class SeatBooking(models.Model):
    STATUS_CHOICES = [
        ('BOOKED', 'Booked'),
        ('CHECKED_IN', 'Checked In'),
        ('CHECKED_OUT', 'Checked Out'),
        ('CANCELLED', 'Cancelled'),
        ('NO_SHOW', 'No Show'),
    ]
    
    BOOKING_TYPES = [
        ('SELF_STUDY', 'Self Study'),
        ('BOOK_BORROW', 'Book Borrowing'),
        ('RESEARCH', 'Research'),
        ('GROUP_WORK', 'Group Work'),
        ('OTHER', 'Other'),
    ]
    
    booking_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='library_bookings')
    
    # Student Information Fields - NEW
    student_name = models.CharField(max_length=200, blank=True)
    student_class = models.CharField(max_length=50, blank=True, help_text="e.g., 10th A, BSc CS - Year 2")
    roll_number = models.CharField(max_length=50, blank=True)
    
    seat = models.ForeignKey(LibrarySeat, on_delete=models.CASCADE, related_name='bookings')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    actual_check_in = models.DateTimeField(null=True, blank=True)
    actual_check_out = models.DateTimeField(null=True, blank=True)
    booking_type = models.CharField(max_length=20, choices=BOOKING_TYPES, default='SELF_STUDY')
    purpose = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='BOOKED')
    book_taken = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date', 'start_time']
    
    def __str__(self):
        return f"{self.student_name or self.student.username} - Seat {self.seat.seat_number} - {self.date}"
    
    @property
    def duration_hours(self):
        if self.actual_check_in and self.actual_check_out:
            duration = self.actual_check_out - self.actual_check_in
            return round(duration.total_seconds() / 3600, 2)
        return None
    
    def save(self, *args, **kwargs):
        # Auto-populate student info if not provided
        if not self.student_name and self.student:
            self.student_name = self.student.get_full_name() or self.student.username
        
        # Get student profile info if available
        if not self.student_class and hasattr(self.student, 'profile'):
            self.student_class = getattr(self.student.profile, 'student_class', '')
        
        if not self.roll_number and hasattr(self.student, 'profile'):
            self.roll_number = getattr(self.student.profile, 'roll_number', '')
        
        super().save(*args, **kwargs)


class LibraryLog(models.Model):
    student = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    seat_number = models.CharField(max_length=10)
    action = models.CharField(max_length=20)
    details = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def set_details(self, data):
        self.details = json.dumps(data)
    
    def get_details(self):
        if self.details:
            try:
                return json.loads(self.details)
            except:
                return {}
        return {}


class LibraryHour(models.Model):
    DAY_CHOICES = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    
    day_of_week = models.IntegerField(choices=DAY_CHOICES, unique=True)
    opening_time = models.TimeField()
    closing_time = models.TimeField()
    is_closed = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['day_of_week']
    
    def __str__(self):
        if self.is_closed:
            return f"{self.get_day_of_week_display()}: Closed"
        return f"{self.get_day_of_week_display()}: {self.opening_time} - {self.closing_time}"
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models
from apps.user_management.models import CustomUser
import os


@login_required
def view_profile(request):
    from apps.user_management.models import StudentProfile
    try:
        profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        profile = None
    
    return render(request, 'student_info/view_profile.html', {'profile': profile})

@login_required
def attendance_report(request):
    if request.user.role != 'student':
        messages.error(request, 'Access denied. This page is for students only.')
        return redirect('user_management:dashboard')
    
    # Get attendance records for the current student
    attendance = Attendance.objects.filter(student=request.user).order_by('-date')
    
    # Calculate attendance statistics
    total_classes = attendance.count()
    present_count = attendance.filter(status=True).count()
    absent_count = total_classes - present_count
    
    # Calculate percentage (handle division by zero)
    if total_classes > 0:
        percentage = round((present_count / total_classes) * 100, 2)
    else:
        percentage = 0
    
    context = {
        'attendance': attendance,
        'total_classes': total_classes,
        'present_count': present_count,
        'absent_count': absent_count,
        'percentage': percentage,
    }
    
    return render(request, 'student_info/attendance_report.html', context)

@login_required
def admissions_view(request):
    context = {
        'user': request.user,
    }
    return render(request, 'dashboard/admissions.html', context)

@login_required
def student_dashboard(request):
    context = {
        'user': request.user,
    }
    return render(request, 'dashboard/student_dashboard.html', context)

class Attendance(models.Model):
    student = models.ForeignKey(
        CustomUser, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'student'}
    )
    date = models.DateField()
    subject = models.CharField(max_length=50)
    status = models.BooleanField(default=False)
    remarks = models.TextField(blank=True)

    class Meta:
        unique_together = ['student', 'date', 'subject']
        ordering = ['-date']

    def __str__(self):
        status_text = "Present" if self.status else "Absent"
        return f"{self.student.username} - {self.date} - {status_text}"


class AdmissionDocument(models.Model):
    DOCUMENT_TYPES = [
        ('admission_form', 'Admission Form'),
        ('id_proof', 'ID Proof'),
        ('certificates', 'Previous Certificates'),
        ('photo', 'Passport Photo'),
    ]
    
    STATUS_CHOICES = [
        ('verified', 'Verified'),
        ('pending', 'Pending Review'),
        ('rejected', 'Rejected'),
    ]
    
    student = models.ForeignKey(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='admission_documents',
        limit_choices_to={'role': 'student'}
    )
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPES)
    document_file = models.FileField(upload_to='admission_documents/%Y/%m/')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    upload_date = models.DateTimeField(auto_now_add=True)
    verified_date = models.DateTimeField(null=True, blank=True)
    remarks = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['student', 'document_type']
        ordering = ['-upload_date']
    
    def __str__(self):
        return f"{self.student.username} - {self.get_document_type_display()}"
    
    def get_file_extension(self):
        if self.document_file:
            return os.path.splitext(self.document_file.name)[1].lower()
        return ''
    
    def get_file_size_mb(self):
        if self.document_file:
            return round(self.document_file.size / (1024 * 1024), 2)
        return 0
    
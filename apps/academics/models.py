# apps/academics/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
import os

class Course(models.Model):
    PROGRAM_CHOICES = [
        ('bca', 'BCA'),
        ('bsc_cs', 'BCS'),
        ('bcom', 'BCOM'),
        ('mca', 'MCA'),
        ('msc_cs', 'MCS'),
        ('other', 'Other'),
    ]
    
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    program_type = models.CharField(max_length=20, choices=PROGRAM_CHOICES, default='other')
    description = models.TextField(blank=True)
    duration_years = models.IntegerField(default=3)
    total_semesters = models.IntegerField(default=6)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.code} - {self.name}"
    
    class Meta:
        ordering = ['code']

class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True, related_name='subjects')
    semester = models.IntegerField(choices=[
        (1, 'Semester 1'),
        (2, 'Semester 2'),
        (3, 'Semester 3'),
        (4, 'Semester 4'),
        (5, 'Semester 5'),
        (6, 'Semester 6'),
        (7, 'Semester 7'),
        (8, 'Semester 8'),
    ], null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        if self.course:
            return f"{self.course.code} - {self.code} - {self.name}"
        return f"{self.code} - {self.name}"
    
    class Meta:
        ordering = ['course', 'semester', 'code']

class Note(models.Model):
    CATEGORY_CHOICES = [
        ('lecture', 'Lecture Notes'),
        ('assignment', 'Assignment'),
        ('tutorial', 'Tutorial'),
        ('exam', 'Exam Papers'),
        ('reference', 'Reference Material'),
        ('other', 'Other'),
    ]
    
    SEMESTER_CHOICES = [
        (1, 'Semester 1'),
        (2, 'Semester 2'),
        (3, 'Semester 3'),
        (4, 'Semester 4'),
        (5, 'Semester 5'),
        (6, 'Semester 6'),
        (7, 'Semester 7'),
        (8, 'Semester 8'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='notes')
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='uploaded_notes')
    file = models.FileField(upload_to='notes/%Y/%m/%d/')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='lecture')
    semester = models.IntegerField(choices=SEMESTER_CHOICES, default=1)
    year = models.IntegerField(default=timezone.now().year)
    file_size = models.IntegerField(blank=True, null=True)
    file_type = models.CharField(max_length=50, blank=True)
    downloads = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.title
    
    def get_file_extension(self):
        """Get file extension"""
        if self.file:
            return os.path.splitext(self.file.name)[1]
        return ''
    
    def get_file_name(self):
        """Get file name without path"""
        if self.file:
            return os.path.basename(self.file.name)
        return ''
    
    def get_file_size_display(self):
        """Get human-readable file size"""
        if self.file_size:
            size = self.file_size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
        return '0 B'
    
    def save(self, *args, **kwargs):
        if self.file and not self.file_size:
            self.file_size = self.file.size
            self.file_type = os.path.splitext(self.file.name)[1]
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-created_at']

class DownloadHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='downloads')
    note = models.ForeignKey(Note, on_delete=models.CASCADE, related_name='download_history')
    downloaded_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    
    class Meta:
        ordering = ['-downloaded_at']
        verbose_name_plural = 'Download Histories'
    
    def __str__(self):
        return f"{self.user.username} downloaded {self.note.title}"
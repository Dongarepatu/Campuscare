from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Course, AdmissionForm

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Admin interface for Course model"""
    list_display = ['name', 'code', 'duration', 'seats_available', 'fees', 'is_active', 'created_at']
    list_filter = ['is_active', 'duration', 'created_at']
    search_fields = ['name', 'code', 'description']
    list_editable = ['is_active', 'seats_available']
    ordering = ['name']
    
    fieldsets = (
        ('Course Information', {
            'fields': ('name', 'code', 'duration', 'description')
        }),
        ('Admission Details', {
            'fields': ('seats_available', 'fees', 'eligibility')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        # Make code readonly after creation
        if obj:
            return ['code', 'created_at']
        return ['created_at']


@admin.register(AdmissionForm)
class AdmissionFormAdmin(admin.ModelAdmin):
    """Admin interface for Admission applications"""
    list_display = [
        'application_id',
        'student_name',
        'email',
        'phone',
        'course',
        'marks_obtained',
        'status_badge',
        'application_date',
    ]
    list_filter = [
        'status',
        'course',
        'gender',
        'application_date',
        'passing_year'
    ]
    search_fields = [
        'student_name',
        'email',
        'phone',
        'father_name',
        'mother_name',
        'id'
    ]
    date_hierarchy = 'application_date'
    ordering = ['-application_date']
    
    readonly_fields = [
        'application_date',
        'updated_at',
        'user',
        'application_summary'
    ]
    
    fieldsets = (
        ('Application Details', {
            'fields': ('application_summary', 'user', 'application_date', 'updated_at')
        }),
        ('Personal Information', {
            'fields': (
                'student_name',
                'father_name',
                'mother_name',
                'date_of_birth',
                'gender'
            )
        }),
        ('Contact Information', {
            'fields': (
                'email',
                'phone',
                'alternate_phone',
                'address',
                'city',
                'state',
                'pincode'
            )
        }),
        ('Academic Information', {
            'fields': (
                'course',
                'previous_qualification',
                'board_university',
                'passing_year',
                'marks_obtained'
            )
        }),
        ('Application Status', {
            'fields': ('status', 'remarks', 'reviewed_by'),
            'classes': ('wide',)
        }),
    )
    
    # Actions
    actions = [
        'mark_as_under_review',
        'mark_as_approved',
        'mark_as_rejected',
        'export_to_csv'
    ]
    
    def application_id(self, obj):
        """Display formatted application ID"""
        return f"APP-{obj.id:05d}"
    application_id.short_description = "Application ID"
    
    def status_badge(self, obj):
        """Display status as colored badge"""
        colors = {
            'pending': '#6c757d',
            'under_review': '#ffc107',
            'approved': '#28a745',
            'rejected': '#dc3545',
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-size: 11px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = "Status"
    
    def application_summary(self, obj):
        """Display a summary box for the application"""
        if obj.id:
            html = f"""
            <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; border-left: 4px solid #007bff;">
                <h3 style="margin-top: 0;">Application #{obj.id}</h3>
                <p><strong>Student:</strong> {obj.student_name}</p>
                <p><strong>Course:</strong> {obj.course.name}</p>
                <p><strong>Status:</strong> {obj.get_status_display()}</p>
                <p><strong>Applied:</strong> {obj.application_date.strftime('%d %b %Y, %I:%M %p')}</p>
            </div>
            """
            return mark_safe(html)
        return "New Application"
    application_summary.short_description = "Summary"
    
    def save_model(self, request, obj, form, change):
        """Save model and track who reviewed it"""
        if change and 'status' in form.changed_data:
            obj.reviewed_by = request.user
            # Here you can add email notification logic
            # self.send_status_update_email(obj)
        super().save_model(request, obj, form, change)
    
    # Action methods
    def mark_as_under_review(self, request, queryset):
        updated = queryset.update(status='under_review', reviewed_by=request.user)
        self.message_user(request, f'{updated} applications marked as Under Review.')
    mark_as_under_review.short_description = "Mark selected as Under Review"
    
    def mark_as_approved(self, request, queryset):
        updated = queryset.update(status='approved', reviewed_by=request.user)
        self.message_user(request, f'{updated} applications approved.')
    mark_as_approved.short_description = "Approve selected applications"
    
    def mark_as_rejected(self, request, queryset):
        updated = queryset.update(status='rejected', reviewed_by=request.user)
        self.message_user(request, f'{updated} applications rejected.')
    mark_as_rejected.short_description = "Reject selected applications"
    
    def export_to_csv(self, request, queryset):
        """Export selected applications to CSV"""
        import csv
        from django.http import HttpResponse
        from datetime import datetime
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="applications_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'ID', 'Student Name', 'Email', 'Phone', 'Course', 
            'Marks', 'Status', 'Application Date'
        ])
        
        for app in queryset:
            writer.writerow([
                app.id,
                app.student_name,
                app.email,
                app.phone,
                app.course.name,
                app.marks_obtained,
                app.get_status_display(),
                app.application_date.strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        return response
    export_to_csv.short_description = "Export selected to CSV"


# Customize admin site header
admin.site.site_header = "CampusCare Administration"
admin.site.site_title = "CampusCare Admin Portal"
admin.site.index_title = "Welcome to CampusCare Administration"
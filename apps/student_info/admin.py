from django.contrib import admin
from apps.student_info.models import Attendance, AdmissionDocument


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'date', 'subject', 'status', 'remarks']
    list_filter = ['status', 'subject', 'date']
    search_fields = ['student__username', 'student__email', 'subject']
    date_hierarchy = 'date'
    ordering = ['-date']
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('student')


@admin.register(AdmissionDocument)
class AdmissionDocumentAdmin(admin.ModelAdmin):
    list_display = ['student', 'document_type', 'status', 'upload_date', 'verified_date']
    list_filter = ['status', 'document_type', 'upload_date']
    search_fields = ['student__username', 'student__email']
    date_hierarchy = 'upload_date'
    ordering = ['-upload_date']
    readonly_fields = ['upload_date']
    
    fieldsets = (
        ('Student Information', {
            'fields': ('student',)
        }),
        ('Document Details', {
            'fields': ('document_type', 'document_file', 'status')
        }),
        ('Verification', {
            'fields': ('verified_date', 'remarks', 'upload_date')
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('student')
    
    def save_model(self, request, obj, form, change):
        if obj.status == 'verified' and not obj.verified_date:
            from django.utils import timezone
            obj.verified_date = timezone.now()
        super().save_model(request, obj, form, change)
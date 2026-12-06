from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count
from .models import Note, Subject, DownloadHistory, Course

class CourseAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'program_type', 'duration_years', 'total_semesters', 'subjects_count', 'created_at']
    list_filter = ['program_type', 'duration_years', 'created_at']
    search_fields = ['code', 'name', 'description']
    readonly_fields = ['created_at', 'subjects_count_display']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('code', 'name', 'program_type', 'description')
        }),
        ('Duration', {
            'fields': ('duration_years', 'total_semesters')
        }),
        ('Statistics', {
            'fields': ('subjects_count_display', 'created_at')
        }),
    )
    
    def subjects_count(self, obj):
        return obj.subjects.count()
    subjects_count.short_description = 'Subjects'
    
    def subjects_count_display(self, obj):
        count = obj.subjects.count()
        url = reverse('admin:academics_subject_changelist')
        return format_html(
            '<a href="{}?course__id__exact={}">{}</a> subjects',
            url, obj.id, count
        )
    subjects_count_display.short_description = 'Total Subjects'

class NoteAdmin(admin.ModelAdmin):
    list_display = [
        'title', 
        'subject', 
        'uploaded_by', 
        'category', 
        'semester', 
        'downloads',
        'created_at_display',
        'is_active',
        'file_preview'
    ]
    
    list_filter = [
        'subject',
        'category', 
        'semester',
        'is_active',
        'created_at',
        'year'
    ]
    
    search_fields = [
        'title',
        'description',
        'subject__name',
        'subject__code',
        'uploaded_by__username',
        'uploaded_by__email'
    ]
    
    readonly_fields = [
        'created_at',
        'updated_at',
        'downloads',
        'file_size',
        'file_type',
        'download_count_display',
        'file_info_display'
    ]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'subject', 'category', 'semester', 'year', 'is_active')
        }),
        ('File Information', {
            'fields': ('file', 'file_info_display', 'file_size', 'file_type')
        }),
        ('Upload Information', {
            'fields': ('uploaded_by', 'created_at', 'updated_at')
        }),
        ('Statistics', {
            'fields': ('downloads', 'download_count_display')
        }),
    )
    
    date_hierarchy = 'created_at'
    
    list_per_page = 25
    
    def created_at_display(self, obj):
        return obj.created_at.strftime("%Y-%m-%d %H:%M")
    created_at_display.short_description = 'Uploaded'
    created_at_display.admin_order_field = 'created_at'
    
    def file_preview(self, obj):
        if obj.file:
            ext = obj.get_file_extension()
            if ext == '.pdf':
                icon = '📄'
                color = 'text-danger'
            elif ext in ['.doc', '.docx']:
                icon = '📝'
                color = 'text-primary'
            elif ext in ['.ppt', '.pptx']:
                icon = '📊'
                color = 'text-warning'
            else:
                icon = '📎'
                color = 'text-secondary'
            return format_html(f'<span class="{color}" style="font-size: 1.2em;">{icon}</span>')
        return '-'
    file_preview.short_description = 'File'
    
    def download_count_display(self, obj):
        return f"{obj.downloads} downloads"
    download_count_display.short_description = 'Downloads'
    
    def file_info_display(self, obj):
        if obj.file:
            return format_html(
                '<strong>File:</strong> {}<br>'
                '<strong>Size:</strong> {}<br>'
                '<strong>Type:</strong> {}',
                obj.get_file_name(),
                obj.get_file_size_display(),
                obj.get_file_extension().upper()
            )
        return 'No file uploaded'
    file_info_display.short_description = 'File Details'
    
    actions = ['mark_as_active', 'mark_as_inactive', 'reset_download_count']
    
    def mark_as_active(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} notes marked as active.")
    mark_as_active.short_description = "Mark selected notes as active"
    
    def mark_as_inactive(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"{updated} notes marked as inactive.")
    mark_as_inactive.short_description = "Mark selected notes as inactive"
    
    def reset_download_count(self, request, queryset):
        updated = queryset.update(downloads=0)
        self.message_user(request, f"Download count reset for {updated} notes.")
    reset_download_count.short_description = "Reset download count"
    
    def get_ordering(self, request):
        return ['-created_at']
    
    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.uploaded_by = request.user
            if obj.file:
                obj.file_size = obj.file.size
                obj.file_type = obj.get_file_extension()
        super().save_model(request, obj, form, change)

class SubjectAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'course', 'semester', 'notes_count', 'created_at']
    list_filter = ['course', 'semester', 'created_at']
    search_fields = ['code', 'name', 'description']
    readonly_fields = ['created_at', 'notes_count_display']
    fieldsets = (
        ('Basic Information', {
            'fields': ('code', 'name', 'course', 'semester', 'description')
        }),
        ('Statistics', {
            'fields': ('notes_count_display', 'created_at')
        }),
    )
    
    def notes_count(self, obj):
        return obj.notes.count()
    notes_count.short_description = 'Total Notes'
    
    def notes_count_display(self, obj):
        count = obj.notes.count()
        url = reverse('admin:academics_note_changelist')
        return format_html(
            '<a href="{}?subject__id__exact={}">{}</a> notes',
            url, obj.id, count
        )
    notes_count_display.short_description = 'Notes Count'

class DownloadHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'note', 'downloaded_at', 'ip_address']
    list_filter = ['downloaded_at', 'note__subject', 'note__category']
    search_fields = [
        'user__username',
        'user__email',
        'note__title',
        'ip_address'
    ]
    readonly_fields = ['downloaded_at']
    date_hierarchy = 'downloaded_at'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'note')
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False

admin.site.register(Course, CourseAdmin)
admin.site.register(Note, NoteAdmin)
admin.site.register(Subject, SubjectAdmin)
admin.site.register(DownloadHistory, DownloadHistoryAdmin)

admin.site.site_header = "Campus Care Academics Admin"
admin.site.site_title = "Campus Care Academics Admin"
admin.site.index_title = "Welcome to Campus Care Academics Administration"
from django.contrib import admin
from .models import Staff  

@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ['user', 'employee_id', 'department', 'position', 'is_active']
    search_fields = ['employee_id', 'user__username', 'user__first_name', 'user__last_name']
    list_filter = ['department', 'position', 'is_active']
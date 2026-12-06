# apps/staff_management/urls.py
from django.urls import path
from . import views

app_name = 'staff_management'

urlpatterns = [
    # ADD THIS LINE - Root URL for /staff/
    path('', views.staff_directory, name='staff_dashboard'),
    
    # Staff directory and management
    path('directory/', views.staff_directory, name='staff_directory'),
    path('add/', views.add_staff, name='add_staff'),
    path('edit/<int:staff_id>/', views.edit_staff, name='edit_staff'),
    path('delete/<int:staff_id>/', views.delete_staff, name='delete_staff'),
    
    # Student management
    path('students/', views.view_students, name='view_students'),
    
    # Leave management
    path('leave/', views.leave_management, name='leave_management'),
]
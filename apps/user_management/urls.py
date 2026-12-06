# apps/user_management/urls.py
from django.urls import path
from . import views

app_name = 'user_management'

urlpatterns = [
    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('logout-confirm/', views.logout_confirm, name='logout_confirm'),
    
    # Profile
    path('profile/', views.profile, name='profile'),
    
    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('admin-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    
    # Admissions
    path('admission/apply/', views.admission_apply, name='admission_apply'),
    path('admission/status/', views.admission_status, name='admission_status'),
    path('admission/documents/', views.admission_documents, name='admission_documents'),
    path('admission/documents/<int:application_id>/', views.admission_documents, name='admission_documents_with_id'),
    
    # Admin - Staff Management
    path('admin/staff/create/', views.admin_create_staff, name='admin_create_staff'),
    path('admin/staff/', views.admin_staff_list, name='admin_staff_list'),
    path('admin/staff/<int:user_id>/delete/', views.admin_delete_staff, name='admin_delete_staff'),
    
    # Admin - Student Management
    path('admin/students/', views.admin_student_list, name='admin_student_list'),
   
    
    # Utility
    path('fix-admin-roles/', views.fix_admin_roles_view, name='fix_admin_roles'),
]
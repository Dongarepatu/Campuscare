# campuscare/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect

# Import views from user_management app
from apps.user_management import views as user_views
from apps.user_management.views import fix_admin_roles_view

def admin_staff_redirect(request):
    """Redirect /admin/staff/ to staff management app directory"""
    return redirect('/staff/directory/')

def admin_staff_create_redirect(request):
    """Redirect /admin/staff/create/ to staff creation in admin"""
    return redirect('/admin/user_management/customuser/add/')

def admin_students_redirect(request):
    """Redirect /admin/students/ to student profiles in admin panel"""
    return redirect('/admin/user_management/studentprofile/')

urlpatterns = [
    # Main pages
    path('', user_views.home, name='home'),
    path('features/', user_views.features, name='features'),
    path('about/', user_views.about, name='about'),
    path('contact/', user_views.contact, name='contact'),
    path('dashboard/', user_views.dashboard_view, name='dashboard'),
    
    # Admin redirects - MUST COME BEFORE admin.site.urls
    path('admin/staff/', admin_staff_redirect, name='admin_staff_redirect'),
    path('admin/staff/create/', admin_staff_create_redirect, name='admin_staff_create_redirect'),
    path('admin/students/', admin_students_redirect, name='admin_students_redirect'),
    path('admin/', admin.site.urls),
    
    # User Management - at root level for cleaner URLs
    path('', include('apps.user_management.urls')),
    
    # Other apps
    path('academics/', include('apps.academics.urls')),
    path('student/', include('apps.student_info.urls')),
    path('staff/', include('apps.staff_management.urls')),
    path('admissions/', include('apps.admissions.urls')),
    path('study-materials/', RedirectView.as_view(pattern_name='academics:notes_list', permanent=False)),
    
    # Authentication URLs
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    
    # Library
    path('library/', include('apps.library.urls')),
    path('fix-admin/', fix_admin_roles_view, name='fix_admin_roles'),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
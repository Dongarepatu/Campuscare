from django.urls import path
from . import views

app_name = 'admissions'

urlpatterns = [
    # Public URLs
    path('', views.admission_home, name='home'),
    path('courses/', views.course_list, name='course_list'),
    path('courses/<int:pk>/', views.course_detail, name='course_detail'),
    
    # Application submission
    path('apply/', views.submit_form, name='submit_form'),
    
    # Application tracking
    path('track/', views.track_status_by_email, name='track_by_email'),
    path('track/<int:pk>/', views.track_status, name='track_status'),
    
    # Student dashboard (requires login)
    path('my-applications/', views.my_applications, name='my_applications'),
    path('my-applications/<int:pk>/delete/', views.delete_application, name='delete_application'),
    
    # Admin/Staff URLs (requires login and permissions)
    path('manage/', views.all_applications, name='all_applications'),
    path('manage/<int:pk>/', views.application_detail, name='application_detail'),
    path('manage/<int:pk>/approve/', views.quick_approve, name='quick_approve'),
    path('manage/<int:pk>/reject/', views.quick_reject, name='quick_reject'),
]
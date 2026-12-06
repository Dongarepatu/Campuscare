from django.urls import path
from . import views

app_name = 'student_info'

urlpatterns = [
    path('profile/', views.view_profile, name='view_profile'),
    path('attendance/', views.attendance_report, name='attendance_report'),
    path('admissions/', views.admissions_view, name='admissions'),
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    #path('admissions/', views.admissions_view, name='admissions'),
    path('admissions/apply/', views.apply_admission_form, name='apply_admission_form'),
    path('admissions/upload/<str:doc_type>/', views.upload_document, name='upload_document'),
    path('admissions/download/<str:doc_type>/', views.download_document, name='download_document'),
    path('admissions/print-card/', views.print_admission_card, name='print_admission_card'),
]
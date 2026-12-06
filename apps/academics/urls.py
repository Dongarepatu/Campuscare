# apps/academics/urls.py
from django.urls import path
from . import views

app_name = 'academics'

urlpatterns = [
    # Student & Staff Views
    path('', views.notes_list, name='notes_list'),  # academics/
    path('notes/', views.notes_list, name='notes_list'),  # ADD THIS LINE - academics/notes/
    path('notes/<int:note_id>/', views.note_detail, name='note_detail'),
    path('notes/<int:note_id>/download/', views.download_notes, name='download_notes'),
    path('upload/', views.upload_notes, name='upload_notes'),
    path('my-uploads/', views.my_uploads, name='my_uploads'),
    path('notes/<int:note_id>/delete/', views.delete_note, name='delete_note'),
    
    # Download history URLs
    path('download-history/', views.download_history, name='download_history'),
    path('admin/download-history/', views.admin_download_history, name='admin_download_history'),
    path('admin/notes/', views.admin_notes_list, name='admin_notes_list'),
    path('admin/notes/<int:note_id>/toggle/', views.admin_toggle_note_status, name='admin_toggle_note_status'),
    
    path('subjects/', views.subjects_list, name='subjects_list'),
]
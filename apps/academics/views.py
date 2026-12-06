# apps/academics/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404, HttpResponse, HttpResponseRedirect
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.utils.text import slugify
from django.db import OperationalError, DatabaseError
from django.utils import timezone
from django.urls import reverse
from datetime import datetime, timedelta
import os

from .models import Note, Subject, DownloadHistory, Course
from .forms import NoteUploadForm

def get_academics_stats(request):
    """Get real-time statistics for the current user"""
    stats = {
        'total_notes_count': 0,
        'my_downloads_count': 0,
        'today_downloads_count': 0,
        'my_uploads_count': 0,
        'total_subjects_count': 0,
    }
    
    if request.user.is_authenticated:
        try:
            # Get total active notes
            stats['total_notes_count'] = Note.objects.filter(is_active=True).count()
            
            # Get user's download count
            stats['my_downloads_count'] = DownloadHistory.objects.filter(user=request.user).count()
            
            # Get today's downloads for current user
            today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
            stats['today_downloads_count'] = DownloadHistory.objects.filter(
                user=request.user,
                downloaded_at__gte=today_start
            ).count()
            
            # Get user's uploads count
            stats['my_uploads_count'] = Note.objects.filter(uploaded_by=request.user).count()
            
            # Get total subjects
            stats['total_subjects_count'] = Subject.objects.count()
            
        except Exception as e:
            # Database might not be ready yet
            print(f"Error getting stats: {e}")
            # Return default values
            pass
    
    return stats

# Apply this decorator to all views that use base_academics.html
def add_academics_stats(view_func):
    """Decorator to add academics stats to view context"""
    def wrapper(request, *args, **kwargs):
        # Call the original view function
        response = view_func(request, *args, **kwargs)
        
        # If response is HttpResponse (like redirect), return as is
        if isinstance(response, HttpResponse) and not isinstance(response, HttpResponseRedirect):
            # For FileResponse or other HttpResponse types
            return response
        
        # If it's a redirect, return as is
        if isinstance(response, HttpResponseRedirect):
            return response
        
        # For render responses, we need to get the template and context
        if hasattr(response, 'rendered_content'):
            # This is a TemplateResponse or similar
            response.context_data.update(get_academics_stats(request))
            return response
        
        # For regular render calls in views, we handle it differently
        # We'll add stats in each view individually instead
        return response
    
    return wrapper

# FIX: Remove decorator from problematic view
@login_required
def notes_list(request):
    try:
        # Get query parameters
        search_query = request.GET.get('search', '')
        subject_filter = request.GET.get('subject', '')
        category_filter = request.GET.get('category', '')
        semester_filter = request.GET.get('semester', '')
        
        # Start with all active notes
        notes = Note.objects.filter(is_active=True).select_related('subject', 'uploaded_by')
        
        # Apply filters
        if search_query:
            notes = notes.filter(
                Q(title__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(subject__name__icontains=search_query)
            )
        
        if subject_filter:
            notes = notes.filter(subject__code=subject_filter)
        
        if category_filter:
            notes = notes.filter(category=category_filter)
        
        if semester_filter:
            notes = notes.filter(semester=semester_filter)
        
        # Get all subjects for filter dropdown
        subjects = Subject.objects.all()
        
        # Get category choices
        category_choices = Note.CATEGORY_CHOICES
        
        # Get semester choices
        semester_choices = Note.SEMESTER_CHOICES
        
        # Pagination
        paginator = Paginator(notes, 10)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context = {
            'page_obj': page_obj,
            'subjects': subjects,
            'category_choices': category_choices,
            'semester_choices': semester_choices,
            'search_query': search_query,
            'selected_subject': subject_filter,
            'selected_category': category_filter,
            'selected_semester': semester_filter,
        }
        
        # Add real-time stats directly
        context.update(get_academics_stats(request))
        
        # Try to render the template
        try:
            return render(request, 'academics/notes_list.html', context)
        except:
            # Fallback if template doesn't exist
            fallback_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Study Materials - CampusCare</title>
                <style>
                    body {{ font-family: Arial, sans-serif; padding: 40px; }}
                    .container {{ max-width: 800px; margin: 0 auto; }}
                    .btn {{ padding: 10px 20px; background: #007bff; color: white; text-decoration: none; border-radius: 5px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>Study Materials</h1>
                    <p>Total Notes Available: {context.get('total_notes_count', 0)}</p>
                    <p>Your Downloads: {context.get('my_downloads_count', 0)}</p>
                    <p>Your Uploads: {context.get('my_uploads_count', 0)}</p>
                    <a href="/dashboard/" class="btn">Back to Dashboard</a>
                </div>
            </body>
            </html>
            """
            return HttpResponse(fallback_html)
        
    except (OperationalError, DatabaseError) as e:
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Database Setup Required</title>
        </head>
        <body>
            <h1>Database Setup Required</h1>
            <p>Run these commands:</p>
            <code>
                python manage.py makemigrations academics<br>
                python manage.py migrate academics
            </code>
            <p><a href="/dashboard/">Back to Dashboard</a></p>
        </body>
        </html>
        """
        return HttpResponse(html_content)
    except Exception as e:
        # Generic error handler
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Error Loading Page</title>
        </head>
        <body>
            <h1>Error Loading Study Materials</h1>
            <p>Please try again later.</p>
            <p><a href="/dashboard/">Back to Dashboard</a></p>
        </body>
        </html>
        """
        return HttpResponse(html_content)

@login_required
def note_detail(request, note_id):
    try:
        note = get_object_or_404(Note.objects.select_related('subject', 'uploaded_by'), id=note_id)
        
        # Check if user has downloaded this note
        has_downloaded = DownloadHistory.objects.filter(user=request.user, note=note).exists()
        
        # Get related notes
        related_notes = Note.objects.filter(
            Q(subject=note.subject) | Q(category=note.category)
        ).exclude(id=note.id).distinct()[:5]
        
        context = {
            'note': note,
            'has_downloaded': has_downloaded,
            'related_notes': related_notes,
        }
        
        # Add real-time stats
        context.update(get_academics_stats(request))
        
        return render(request, 'academics/note_detail.html', context)
    except Exception as e:
        messages.error(request, f'Error loading note details: {str(e)}')
        return redirect('academics:notes_list')

@login_required
def upload_notes(request):
    if request.user.role not in ['staff', 'admin'] and not request.user.is_superuser:
        messages.error(request, 'Only staff and administrators can upload notes.')
        return redirect('academics:notes_list')
    
    if request.method == 'POST':
        form = NoteUploadForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                note = form.save(commit=False)
                note.uploaded_by = request.user
                
                if note.file:
                    note.file_size = note.file.size
                    note.file_type = os.path.splitext(note.file.name)[1]
                
                note.save()
                messages.success(request, 'Note uploaded successfully!')
                return redirect('academics:note_detail', note_id=note.id)
            except Exception as e:
                messages.error(request, f'Error uploading note: {str(e)}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = NoteUploadForm()
    
    context = {'form': form}
    
    # Add real-time stats
    context.update(get_academics_stats(request))
    
    return render(request, 'academics/upload_notes.html', context)

@login_required
def download_notes(request, note_id):
    try:
        note = get_object_or_404(Note, id=note_id)
        
        if not note.file:
            raise Http404("File not found")
        
        # Record download history
        DownloadHistory.objects.create(
            user=request.user,
            note=note,
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        # Increment download count
        note.downloads += 1
        note.save()
        
        # Serve the file
        response = FileResponse(note.file.open(), as_attachment=True)
        filename = slugify(note.title) + os.path.splitext(note.file.name)[1]
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
        
    except Exception as e:
        messages.error(request, f'Error downloading file: {str(e)}')
        return redirect('academics:note_detail', note_id=note_id)

@login_required
def my_uploads(request):
    if request.user.role not in ['staff', 'admin'] and not request.user.is_superuser:
        return redirect('academics:notes_list')
    
    try:
        notes = Note.objects.filter(uploaded_by=request.user).order_by('-created_at')
        
        paginator = Paginator(notes, 10)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context = {'page_obj': page_obj}
        
        # Add real-time stats
        context.update(get_academics_stats(request))
        
        return render(request, 'academics/my_uploads.html', context)
    except Exception as e:
        messages.error(request, f'Error loading your uploads: {str(e)}')
        return redirect('academics:notes_list')

@login_required
def delete_note(request, note_id):
    if request.user.role not in ['staff', 'admin'] and not request.user.is_superuser:
        messages.error(request, 'Permission denied.')
        return redirect('academics:notes_list')
    
    try:
        note = get_object_or_404(Note, id=note_id)
        
        if request.user != note.uploaded_by and request.user.role != 'admin' and not request.user.is_superuser:
            messages.error(request, 'You can only delete your own notes.')
            return redirect('academics:note_detail', note_id=note.id)
        
        if request.method == 'POST':
            note.delete()
            messages.success(request, 'Note deleted successfully.')
            return redirect('academics:notes_list')
        
        context = {'note': note}
        
        # Add real-time stats
        context.update(get_academics_stats(request))
        
        return render(request, 'academics/confirm_delete.html', context)
    except Exception as e:
        messages.error(request, f'Error: {str(e)}')
        return redirect('academics:notes_list')

@login_required
def download_history(request):
    """Download history for current user"""
    try:
        downloads = DownloadHistory.objects.filter(user=request.user).select_related('note', 'note__subject').order_by('-downloaded_at')
        
        # Calculate statistics
        total_downloads = downloads.count()
        
        # This month downloads
        today = timezone.now()
        first_day_of_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        this_month = downloads.filter(downloaded_at__gte=first_day_of_month).count()
        
        # Today downloads
        today_start = today.replace(hour=0, minute=0, second=0, microsecond=0)
        today_count = downloads.filter(downloaded_at__gte=today_start).count()
        
        # Pagination
        paginator = Paginator(downloads, 20)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context = {
            'page_obj': page_obj,
            'total_downloads': total_downloads,
            'this_month': this_month,
            'today_count': today_count,
        }
        
        # Add real-time stats
        context.update(get_academics_stats(request))
        
        return render(request, 'academics/download_history.html', context)
    except Exception as e:
        messages.error(request, f'Error loading download history: {str(e)}')
        return redirect('academics:notes_list')

@login_required
def subjects_list(request):
    """List all subjects with note counts"""
    try:
        subjects = Subject.objects.annotate(
            notes_count=Count('notes')
        ).order_by('code')
        
        total_notes = Note.objects.filter(is_active=True).count()
        
        context = {
            'subjects': subjects,
            'total_notes': total_notes,
        }
        
        # Add real-time stats
        context.update(get_academics_stats(request))
        
        return render(request, 'academics/subjects_list.html', context)
    except Exception as e:
        messages.error(request, f'Error loading subjects: {str(e)}')
        return redirect('academics:notes_list')

@login_required
def admin_download_history(request):
    """Admin view - See ALL download history"""
    if not (request.user.role in ['admin', 'staff'] or request.user.is_superuser):
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('academics:notes_list')
    
    try:
        # Get all downloads with related data
        downloads = DownloadHistory.objects.all().select_related(
            'user', 'note', 'note__subject', 'note__uploaded_by'
        ).order_by('-downloaded_at')
        
        # Calculate statistics
        total_downloads = downloads.count()
        
        # This month downloads
        today = timezone.now()
        first_day_of_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        this_month = downloads.filter(downloaded_at__gte=first_day_of_month).count()
        
        # Today downloads
        today_start = today.replace(hour=0, minute=0, second=0, microsecond=0)
        today_count = downloads.filter(downloaded_at__gte=today_start).count()
        
        # Unique users who downloaded
        unique_users = downloads.values('user').distinct().count()
        
        # Most downloaded notes
        popular_notes = Note.objects.annotate(
            download_count=Count('download_history')
        ).order_by('-download_count')[:5]
        
        # Pagination
        paginator = Paginator(downloads, 50)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context = {
            'page_obj': page_obj,
            'total_downloads': total_downloads,
            'this_month': this_month,
            'today_count': today_count,
            'unique_users': unique_users,
            'popular_notes': popular_notes,
            'is_admin_view': True,
        }
        
        # Add real-time stats
        context.update(get_academics_stats(request))
        
        return render(request, 'academics/admin_download_history.html', context)
    except Exception as e:
        messages.error(request, f'Error loading admin download history: {str(e)}')
        return redirect('academics:notes_list')

@login_required
def admin_notes_list(request):
    """Admin view - Manage all notes"""
    if not (request.user.role in ['admin', 'staff'] or request.user.is_superuser):
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('academics:notes_list')
    
    try:
        # Get all notes
        notes = Note.objects.all().select_related('subject', 'uploaded_by').order_by('-created_at')
        
        # Apply filters if provided
        search_query = request.GET.get('search', '')
        if search_query:
            notes = notes.filter(
                Q(title__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(subject__name__icontains=search_query) |
                Q(uploaded_by__username__icontains=search_query)
            )
        
        # Statistics
        total_notes = notes.count()
        active_notes = notes.filter(is_active=True).count()
        inactive_notes = notes.filter(is_active=False).count()
        total_downloads = DownloadHistory.objects.count()
        
        # Pagination
        paginator = Paginator(notes, 25)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context = {
            'page_obj': page_obj,
            'total_notes': total_notes,
            'active_notes': active_notes,
            'inactive_notes': inactive_notes,
            'total_downloads': total_downloads,
            'search_query': search_query,
        }
        
        # Add real-time stats
        context.update(get_academics_stats(request))
        
        return render(request, 'academics/admin_notes_list.html', context)
    except Exception as e:
        messages.error(request, f'Error loading admin notes: {str(e)}')
        return redirect('academics:notes_list')

@login_required
def admin_toggle_note_status(request, note_id):
    """Admin - Toggle note active/inactive status"""
    if not (request.user.role in ['admin', 'staff'] or request.user.is_superuser):
        messages.error(request, 'Permission denied.')
        return redirect('academics:notes_list')
    
    try:
        note = get_object_or_404(Note, id=note_id)
        note.is_active = not note.is_active
        note.save()
        
        status = "activated" if note.is_active else "deactivated"
        messages.success(request, f'Note "{note.title}" has been {status}.')
        
        return redirect('academics:admin_notes_list')
    except Exception as e:
        messages.error(request, f'Error toggling note status: {str(e)}')
        return redirect('academics:admin_notes_list')
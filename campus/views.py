# campus/views.py - UPDATED WITH CORRECT TEMPLATE PATHS

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404
from django.db.models import Q, Count
from datetime import datetime, timedelta
from .models import *
from .forms import *

# ==================== PUBLIC VIEWS ====================

def home(request):
    """Landing page"""
    courses = Course.objects.all()[:6]
    announcements = Announcement.objects.filter(is_active=True, target_role='')[:3]
    context = {
        'courses': courses,
        'announcements': announcements,
    }
    return render(request, 'home.html', context)

def about(request):
    """About page"""
    return render(request, 'about.html')

def contact(request):
    """Contact page"""
    return render(request, 'contact.html')

# ==================== AUTHENTICATION ====================

def register(request):
    """User registration"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'student'
            user.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to Campus Care.')
            return redirect('dashboard')
    else:
        form = RegistrationForm()
    
    return render(request, 'registration/register.html', {'form': form})

def user_login(request):
    """User login"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name}!')
                return redirect('dashboard')
    else:
        form = LoginForm()
    
    return render(request, 'registration/login.html', {'form': form})

@login_required
def user_logout(request):
    """User logout"""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('home')

# ==================== DASHBOARD ====================

@login_required
def dashboard(request):
    """Main dashboard - role-based"""
    user = request.user
    context = {'user': user}
    
    if user.role == 'student':
        try:
            profile = user.student_profile
            context['profile'] = profile
            context['recent_notes'] = Note.objects.filter(
                course=profile.course, 
                year=profile.year
            ).order_by('-uploaded_at')[:5]
            context['my_bookings'] = SeatBooking.objects.filter(
                student=user, 
                status='active'
            ).order_by('-booking_date')[:5]
        except StudentProfile.DoesNotExist:
            context['needs_profile'] = True
    
    elif user.role == 'staff':
        context['total_notes'] = Note.objects.filter(uploaded_by=user).count()
        context['recent_uploads'] = Note.objects.filter(
            uploaded_by=user
        ).order_by('-uploaded_at')[:5]
    
    elif user.role == 'admin':
        context['total_students'] = User.objects.filter(role='student').count()
        context['total_staff'] = User.objects.filter(role='staff').count()
        context['pending_admissions'] = AdmissionForm.objects.filter(status='pending').count()
        context['total_courses'] = Course.objects.count()
    
    context['announcements'] = Announcement.objects.filter(
        Q(target_role=user.role) | Q(target_role=''),
        is_active=True
    ).order_by('-created_at')[:5]
    
    return render(request, 'dashboard.html', context)

@login_required
def profile(request):
    """View profile"""
    return render(request, 'profile.html')

@login_required
def edit_profile(request):
    """Edit profile"""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    
    return render(request, 'edit_profile.html', {'form': form})

# ==================== ADMISSIONS ====================

def admissions(request):
    """Public admissions page"""
    courses = Course.objects.all()
    return render(request, 'admissions/admissions.html', {'courses': courses})

def apply_admission(request):
    """Apply for admission"""
    if request.method == 'POST':
        form = AdmissionApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Application submitted successfully!')
            return redirect('admission_status')
    else:
        form = AdmissionApplicationForm()
    
    return render(request, 'admissions/apply.html', {'form': form})

def admission_status(request):
    """Check admission status"""
    applications = []
    if request.method == 'POST':
        email = request.POST.get('email')
        applications = AdmissionForm.objects.filter(email=email).order_by('-applied_date')
    
    return render(request, 'admissions/status.html', {'applications': applications})

@login_required
def manage_admissions(request):
    """Admin: Manage all admissions"""
    if request.user.role not in ['admin', 'staff']:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    status_filter = request.GET.get('status', '')
    applications = AdmissionForm.objects.all().order_by('-applied_date')
    
    if status_filter:
        applications = applications.filter(status=status_filter)
    
    context = {
        'applications': applications,
        'status_filter': status_filter,
    }
    return render(request, 'admissions/manage.html', context)

@login_required
def review_admission(request, pk):
    """Review and update admission status"""
    if request.user.role not in ['admin', 'staff']:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    application = get_object_or_404(AdmissionForm, pk=pk)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(AdmissionForm.STATUS_CHOICES):
            application.status = new_status
            application.reviewed_by = request.user
            application.save()
            messages.success(request, f'Application status updated to {new_status}.')
            return redirect('manage_admissions')
    
    return render(request, 'admissions/review.html', {'application': application})

# ==================== LIBRARY ====================

@login_required
def library(request):
    """Library seat availability"""
    seats = LibrarySeat.objects.all().order_by('floor', 'seat_number')
    today = datetime.now().date()
    
    today_bookings = SeatBooking.objects.filter(
        booking_date=today,
        status='active'
    ).values_list('seat_id', flat=True)
    
    context = {
        'seats': seats,
        'today_bookings': list(today_bookings),
    }
    return render(request, 'library/library.html', context)

@login_required
def book_seat(request):
    """Book a library seat"""
    if request.user.role != 'student':
        messages.error(request, 'Only students can book seats.')
        return redirect('library')
    
    if request.method == 'POST':
        form = SeatBookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.student = request.user
            
            existing = SeatBooking.objects.filter(
                seat=booking.seat,
                booking_date=booking.booking_date,
                time_slot=booking.time_slot,
                status='active'
            ).exists()
            
            if existing:
                messages.error(request, 'This seat is already booked for the selected time slot.')
            else:
                booking.save()
                messages.success(request, 'Seat booked successfully!')
                return redirect('my_bookings')
    else:
        form = SeatBookingForm()
        form.fields['seat'].queryset = LibrarySeat.objects.filter(is_available=True)
    
    return render(request, 'library/book_seat.html', {'form': form})

@login_required
def my_bookings(request):
    """View my seat bookings"""
    bookings = SeatBooking.objects.filter(student=request.user).order_by('-booking_date', '-created_at')
    return render(request, 'library/my_bookings.html', {'bookings': bookings})

@login_required
def cancel_booking(request, pk):
    """Cancel a seat booking"""
    booking = get_object_or_404(SeatBooking, pk=pk, student=request.user)
    
    if booking.status == 'active':
        booking.status = 'cancelled'
        booking.save()
        messages.success(request, 'Booking cancelled successfully.')
    else:
        messages.error(request, 'Cannot cancel this booking.')
    
    return redirect('my_bookings')

# ==================== NOTES/ACADEMICS ====================

@login_required
def notes_list(request):
    """List all notes with filters"""
    notes = Note.objects.all().order_by('-uploaded_at')
    
    course_id = request.GET.get('course')
    year = request.GET.get('year')
    subject = request.GET.get('subject')
    
    if course_id:
        notes = notes.filter(course_id=course_id)
    if year:
        notes = notes.filter(year=year)
    if subject:
        notes = notes.filter(subject__icontains=subject)
    
    context = {
        'notes': notes,
        'courses': Course.objects.all(),
    }
    # FIXED: Changed from 'academics/notes_list.html' to 'notes/notes_list.html'
    return render(request, 'notes/notes_list.html', context)

@login_required
def upload_note(request):
    """Upload a note (staff/admin only)"""
    if request.user.role not in ['admin', 'staff']:
        messages.error(request, 'Only staff and admin can upload notes.')
        return redirect('notes_list')
    
    if request.method == 'POST':
        form = NoteUploadForm(request.POST, request.FILES)
        if form.is_valid():
            note = form.save(commit=False)
            note.uploaded_by = request.user
            note.save()
            messages.success(request, 'Note uploaded successfully!')
            return redirect('notes_list')
    else:
        form = NoteUploadForm()
    
    # FIXED: Changed from 'academics/upload_note.html' to 'notes/upload_note.html'
    return render(request, 'notes/upload_note.html', {'form': form})

@login_required
def download_note(request, pk):
    """Download a note"""
    note = get_object_or_404(Note, pk=pk)
    note.downloads += 1
    note.save()
    
    try:
        return FileResponse(note.file.open('rb'), as_attachment=True, filename=note.file.name)
    except Exception:
        raise Http404("File not found")

@login_required
def delete_note(request, pk):
    """Delete a note (uploader/admin only)"""
    note = get_object_or_404(Note, pk=pk)
    
    if request.user == note.uploaded_by or request.user.role == 'admin':
        note.delete()
        messages.success(request, 'Note deleted successfully.')
    else:
        messages.error(request, 'You do not have permission to delete this note.')
    
    return redirect('notes_list')

# ==================== ATTENDANCE ====================

@login_required
def attendance(request):
    """View attendance records"""
    if request.user.role == 'student':
        try:
            profile = request.user.student_profile
            records = Attendance.objects.filter(student=profile).order_by('-date')
            
            total = records.count()
            present = records.filter(status='present').count()
            percentage = (present / total * 100) if total > 0 else 0
            
            context = {
                'records': records,
                'total': total,
                'present': present,
                'percentage': round(percentage, 2),
            }
        except StudentProfile.DoesNotExist:
            messages.error(request, 'Please complete your student profile first.')
            return redirect('edit_profile')
    
    elif request.user.role in ['staff', 'admin']:
        records = Attendance.objects.all().order_by('-date')
        context = {'records': records}
    
    else:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    return render(request, 'attendance/attendance.html', context)

@login_required
def mark_attendance(request):
    """Mark attendance (staff/admin only)"""
    if request.user.role not in ['admin', 'staff']:
        messages.error(request, 'Only staff can mark attendance.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        student_id = request.POST.get('student')
        subject = request.POST.get('subject')
        status = request.POST.get('status')
        date = request.POST.get('date', datetime.now().date())
        
        try:
            student = StudentProfile.objects.get(pk=student_id)
            attendance, created = Attendance.objects.get_or_create(
                student=student,
                date=date,
                subject=subject,
                defaults={'status': status, 'marked_by': request.user}
            )
            if not created:
                attendance.status = status
                attendance.marked_by = request.user
                attendance.save()
            
            messages.success(request, 'Attendance marked successfully!')
        except StudentProfile.DoesNotExist:
            messages.error(request, 'Student not found.')
    
    students = StudentProfile.objects.all()
    return render(request, 'attendance/mark_attendance.html', {'students': students})

# ==================== ANNOUNCEMENTS ====================

@login_required
def announcements(request):
    """View all announcements"""
    user_announcements = Announcement.objects.filter(
        Q(target_role=request.user.role) | Q(target_role=''),
        is_active=True
    ).order_by('-created_at')
    
    return render(request, 'announcements/announcements.html', {'announcements': user_announcements})

@login_required
def create_announcement(request):
    """Create announcement (admin/staff only)"""
    if request.user.role not in ['admin', 'staff']:
        messages.error(request, 'Only admin and staff can create announcements.')
        return redirect('announcements')
    
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.created_by = request.user
            announcement.save()
            messages.success(request, 'Announcement created successfully!')
            return redirect('announcements')
    else:
        form = AnnouncementForm()
    
    return render(request, 'announcements/create_announcement.html', {'form': form})

# ==================== ADMIN PANEL ====================

@login_required
def admin_panel(request):
    """Admin dashboard"""
    if request.user.role != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    context = {
        'total_students': User.objects.filter(role='student').count(),
        'total_staff': User.objects.filter(role='staff').count(),
        'total_courses': Course.objects.count(),
        'pending_admissions': AdmissionForm.objects.filter(status='pending').count(),
        'total_notes': Note.objects.count(),
        'active_bookings': SeatBooking.objects.filter(status='active').count(),
        'recent_registrations': User.objects.order_by('-date_joined')[:10],
    }
    return render(request, 'admin/admin_panel.html', context)

@login_required
def students_list(request):
    """List all students (admin/staff only)"""
    if request.user.role not in ['admin', 'staff']:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    students = StudentProfile.objects.select_related('user', 'course').all()
    
    search = request.GET.get('search')
    if search:
        students = students.filter(
            Q(user__username__icontains=search) |
            Q(user__first_name__icontains=search) |
            Q(user__last_name__icontains=search) |
            Q(roll_number__icontains=search)
        )
    
    return render(request, 'admin/students_list.html', {'students': students})

@login_required
def staff_list(request):
    """List all staff (admin only)"""
    if request.user.role != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    staff = StaffProfile.objects.select_related('user').all()
    return render(request, 'admin/staff_list.html', {'staff': staff})
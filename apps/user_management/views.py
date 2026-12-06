# apps/user_management/views.py - COMPLETE VERSION WITH NEW PAGES
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.db.models import Q, Count
from django.core.paginator import Paginator
from .forms import (
    StudentRegistrationForm, 
    AdminStaffCreationForm,
    UserUpdateForm, 
    StudentProfileForm, 
    AdmissionApplicationForm, 
    AdmissionDocumentForm
)
from .models import StudentProfile, AdmissionApplication, AdmissionDocument

User = get_user_model()


def get_user_context(user):
    """Helper function to get user role context with priority display"""
    if user.is_authenticated:
        # Determine the display label based on priority
        if user.is_admin_user():
            display_name = "Administrator"
        elif user.is_staff_user():
            display_name = "Staff Member"
        elif user.is_student_user():
            display_name = "Student"
        else:
            display_name = user.get_role_display_name()

        return {
            'user_role': user.get_actual_role(),
            'user_role_display': display_name,  # This replaces the hardcoded label
            'is_admin': user.is_admin_user(),
            'is_staff_member': user.is_staff_user(),
            'is_student': user.is_student_user(),
        }
    
    return {
        'user_role': None,
        'user_role_display': None,
        'is_admin': False,
        'is_staff_member': False,
        'is_student': False,
    }


# ============== NEW PAGES - ADD THESE ==============

def home(request):
    """
    Home page view
    Template: templates/home.html
    URL: /
    """
    context = {
        'page_title': 'Home'
    }
    context.update(get_user_context(request.user))
    return render(request, 'home.html', context)


def features(request):
    """
    Features page view
    Template: templates/features.html
    URL: /features/
    """
    context = {
        'page_title': 'Features'
    }
    context.update(get_user_context(request.user))
    return render(request, 'features.html', context)


def about(request):
    """
    About page view
    Template: templates/about.html
    URL: /about/
    """
    context = {
        'page_title': 'About Us'
    }
    context.update(get_user_context(request.user))
    return render(request, 'about.html', context)


def contact(request):
    """
    Contact page view with form handling
    Template: templates/contact.html
    URL: /contact/
    """
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone', '')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        # Process the contact form
        try:
            # You can save to database here or send email
            # Example: ContactMessage.objects.create(name=name, email=email, ...)
            
            # For now, just show success message
            messages.success(request, 'Thank you for contacting us! We will get back to you soon.')
            return redirect('contact')
            
        except Exception as e:
            messages.error(request, 'Sorry, there was an error sending your message. Please try again.')
    
    context = {
        'page_title': 'Contact Us'
    }
    context.update(get_user_context(request.user))
    return render(request, 'contact.html', context)

def register(request):
    """Student registration ONLY"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                
                # Create student profile if not exists
                StudentProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'phone': form.cleaned_data.get('phone', ''),
                        'date_of_birth': form.cleaned_data.get('date_of_birth'),
                    }
                )
                
                # Auto-login the user with "remember me" enabled
                login(request, user)
                request.session.set_expiry(2592000)  # 30 days for new registrations
                
                messages.success(request, f'Student account created successfully! Welcome {user.username}')
                return redirect('dashboard')
                
            except Exception as e:
                messages.error(request, f'Error creating account: {str(e)}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentRegistrationForm()
    
    return render(request, 'user_management/register.html', {'form': form})

def login_view(request):
    """Login view for all users with 'Remember me' functionality"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        remember_me = request.POST.get('remember_me')  # Get checkbox value
        
        print(f"DEBUG: Login attempt for user: {username}, Remember me: {remember_me}")
        
        # Try to authenticate with username
        user = authenticate(request, username=username, password=password)
        
        # If authentication fails, try with email
        if user is None:
            try:
                # Check if input might be an email
                user_by_email = User.objects.get(email=username)
                user = authenticate(request, username=user_by_email.username, password=password)
            except User.DoesNotExist:
                pass
        
        if user is not None:
            if not user.is_active:
                messages.error(request, 'Your account is disabled. Please contact administrator.')
                return render(request, 'user_management/login.html')
            
            # Login the user
            login(request, user)
            
            # IMPORTANT: Handle "Remember me" functionality
            if remember_me:
                # "Remember me" checked - session expires in 30 days
                request.session.set_expiry(2592000)  # 30 days in seconds
                print("DEBUG: Remember me ON - Session expires in 30 days")
            else:
                # "Remember me" NOT checked - session expires when browser closes
                request.session.set_expiry(0)
                print("DEBUG: Remember me OFF - Session expires on browser close")
            
            print(f"DEBUG: User {user.username} logged in successfully")
            print(f"DEBUG: Session will expire in {request.session.get_expiry_age()} seconds")
            
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        else:
            # Give more specific error message
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Invalid password. Please try again.')
            elif User.objects.filter(email=username).exists():
                messages.error(request, 'Invalid password. Please try again.')
            else:
                messages.error(request, 'Invalid username or email. Please check your credentials.')
    
    return render(request, 'user_management/login.html')


@require_POST
@csrf_protect
def custom_logout(request):
    """Logout view"""
    logout(request)
    messages.success(request, 'You have been successfully logged out.')
    return redirect('home')


def logout_confirm(request):
    """Logout confirmation page"""
    context = get_user_context(request.user)
    return render(request, 'user_management/logout_confirm.html', context)

@login_required
def profile(request):
    """User profile"""
    try:
        student_profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        student_profile = None
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, request.FILES, instance=request.user)
        
        if user_form.is_valid():
            user_form.save()
            messages.success(request, 'Profile updated successfully!')
            
            if request.user.is_student_user():
                profile_form = StudentProfileForm(request.POST, instance=student_profile)
                if profile_form.is_valid():
                    profile = profile_form.save(commit=False)
                    if not student_profile:
                        profile.user = request.user
                    profile.save()
                    messages.success(request, 'Student profile updated!')
            
            # FIX: Redirect to the current profile page (not 'profile')
            return redirect('user_management:profile')  # Add namespace
    else:
        user_form = UserUpdateForm(instance=request.user)
        if request.user.is_student_user():
            profile_form = StudentProfileForm(instance=student_profile)
        else:
            profile_form = None
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'student_profile': student_profile,
        'page_title': 'My Profile'
    }
    context.update(get_user_context(request.user))
    return render(request, 'user_management/profile.html', context)

@login_required
def dashboard_view(request):
    """User dashboard - Routes to appropriate dashboard based on role"""
    user = request.user
    
    # Get real-time stats
    try:
        # Get total students count
        total_students_count = User.objects.filter(role='student').count()
        
        # Get user's uploads count if they're staff/admin
        my_uploads_count = 0
        if user.is_staff_user() or user.is_admin_user():
            try:
                from apps.academics.models import Note
                my_uploads_count = Note.objects.filter(uploaded_by=user).count()
            except:
                try:
                    from academics.models import Note
                    my_uploads_count = Note.objects.filter(uploaded_by=user).count()
                except:
                    pass
        
    except Exception as e:
        print(f"Error getting stats: {e}")
        total_students_count = 0
        my_uploads_count = 0
    
    # If user is admin or superuser, redirect to admin dashboard
    if user.is_admin_user():
        return admin_dashboard_view(request)
    
    # Regular student/staff dashboard
    context = {
        'user': user, 
        'page_title': 'Dashboard',
        # Add real-time stats
        'total_students_count': total_students_count,
        'my_uploads_count': my_uploads_count,
    }
    context.update(get_user_context(user))
    
    return render(request, 'dashboard/dashboard.html', context)


def is_admin(user):
    """Check if user is admin"""
    return user.is_authenticated and user.is_admin_user()


@login_required
@user_passes_test(is_admin)
def admin_dashboard_view(request):
    """Admin Dashboard with statistics"""
    
    # Get user statistics
    total_users = User.objects.count()
    admin_users = User.objects.filter(Q(role='admin') | Q(is_superuser=True)).count()
    staff_users = User.objects.filter(role='staff').count()
    student_users = StudentProfile.objects.count()
    
    # Get recent users (last 10)
    #recent_users = User.objects.all().order_by('-date_joined')[:10]
    
    # Get total notes and downloads
    try:
        from apps.academics.models import Note, DownloadHistory
        total_notes = Note.objects.filter(is_active=True).count()
        total_downloads = DownloadHistory.objects.count()
        # Get admin's uploads count
        my_uploads_count = Note.objects.filter(uploaded_by=request.user).count()
    except:
        total_notes = 0
        total_downloads = 0
        my_uploads_count = 0
    
    # Get recent admissions if the app exists
    try:
        recent_applications = AdmissionApplication.objects.all().order_by('-created_at')[:5]
        pending_admissions = AdmissionApplication.objects.filter(status='submitted').count()
    except:
        recent_applications = []
        pending_admissions = 0
    
    context = {
        'total_users': total_users,
        'admin_users': admin_users,
        'staff_users': staff_users,
        'student_users': student_users,
        'total_notes': total_notes,
        'total_downloads': total_downloads,
        #'recent_users': recent_users,
        'recent_applications': recent_applications,
        'pending_admissions': pending_admissions,
        'my_uploads_count': my_uploads_count,  # Add admin's upload count
        'page_title': 'Admin Dashboard',
    }
    context.update(get_user_context(request.user))
    
    return render(request, 'user_management/admin_dashboard.html', context)


@login_required
def admission_apply(request):
    """Admission application for students"""
    if not request.user.is_student_user():
        messages.error(request, "Only students can apply for admission.")
        return redirect('dashboard')
    
    existing_application = AdmissionApplication.objects.filter(
        student=request.user
    ).first()
    
    if request.method == 'POST':
        if existing_application:
            form = AdmissionApplicationForm(
                request.POST, 
                request.FILES, 
                instance=existing_application,
                user=request.user
            )
        else:
            form = AdmissionApplicationForm(
                request.POST, 
                request.FILES, 
                user=request.user
            )
        
        if form.is_valid():
            admission = form.save(commit=False)
            admission.student = request.user
            
            if 'submit_application' in request.POST:
                admission.status = 'submitted'
                admission.submission_date = timezone.now()
                messages.success(request, "Admission application submitted successfully!")
            else:
                admission.status = 'draft'
                messages.info(request, "Admission application saved as draft.")
            
            admission.save()
            return redirect('admission_status')
    else:
        if existing_application:
            form = AdmissionApplicationForm(instance=existing_application, user=request.user)
        else:
            form = AdmissionApplicationForm(user=request.user)
    
    context = {
        'form': form,
        'existing_application': existing_application,
        'page_title': 'Admission Application'
    }
    context.update(get_user_context(request.user))
    return render(request, 'admissions/submit_form.html', context)


@login_required
def admission_status(request):
    """View admission application status"""
    applications = AdmissionApplication.objects.filter(student=request.user).order_by('-created_at')
    current_application = applications.first() if applications.exists() else None
    
    context = {
        'applications': applications,
        'current_application': current_application,
        'page_title': 'Admission Status'
    }
    context.update(get_user_context(request.user))
    return render(request, 'user_management/admission_status.html', context)


@login_required
def admission_documents(request, application_id=None):
    """Upload admission documents"""
    if not request.user.is_student_user():
        messages.error(request, "Only students can upload documents.")
        return redirect('dashboard')
    
    if application_id:
        application = get_object_or_404(AdmissionApplication, id=application_id, student=request.user)
    else:
        application = AdmissionApplication.objects.filter(student=request.user).first()
    
    if not application:
        messages.warning(request, "Please create an admission application first.")
        return redirect('admission_apply')
    
    documents = AdmissionDocument.objects.filter(admission=application)
    
    if request.method == 'POST':
        form = AdmissionDocumentForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save(commit=False)
            document.admission = application
            document.save()
            messages.success(request, "Document uploaded successfully!")
            return redirect('admission_documents', application_id=application.id)
    else:
        form = AdmissionDocumentForm()
    
    context = {
        'application': application,
        'documents': documents,
        'form': form,
        'page_title': 'Admission Documents'
    }
    context.update(get_user_context(request.user))
    return render(request, 'user_management/admission_documents.html', context)


@login_required
@user_passes_test(is_admin)
def admin_create_staff(request):
    """Admin creates staff accounts"""
    if request.method == 'POST':
        form = AdminStaffCreationForm(request.POST)
        if form.is_valid():
            staff_user = form.save()
            messages.success(request, f'Staff account created for {staff_user.username}')
            return redirect('user_management:admin_staff_list')
    else:
        form = AdminStaffCreationForm()
    
    context = {'form': form, 'page_title': 'Create Staff Account'}
    context.update(get_user_context(request.user))
    return render(request, 'user_management/admin/create_staff.html', context)


@login_required
@user_passes_test(is_admin)
def admin_staff_list(request):
    """List all staff accounts"""
    staff_users = User.objects.filter(role='staff').order_by('-date_joined')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        staff_users = staff_users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(staff_users, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'total_staff': staff_users.count(),
        'search_query': search_query,
        'page_title': 'Staff Management'
    }
    context.update(get_user_context(request.user))
    return render(request, 'user_management/admin/staff_list.html', context)


@login_required
@user_passes_test(is_admin)
def admin_delete_staff(request, user_id):
    """Delete staff account"""
    staff_user = get_object_or_404(User, id=user_id, role='staff')
    
    if request.method == 'POST':
        username = staff_user.username
        staff_user.delete()
        messages.success(request, f'Staff account {username} deleted successfully.')
        return redirect('user_management:admin_staff_list')
    
    context = {
        'staff_user': staff_user,
        'page_title': 'Delete Staff Account'
    }
    context.update(get_user_context(request.user))
    return render(request, 'user_management/admin/delete_staff_confirm.html', context)


# apps/user_management/views.py - UPDATE admin_student_list view
@login_required
@user_passes_test(is_admin)
def admin_student_list(request):
    """Admin view - List all students"""
    students = User.objects.filter(role='student').select_related('student_profile').order_by('-date_joined')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        students = students.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(students, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'total_students': students.count(),
        'search_query': search_query,
        'page_title': 'Student Management',
    }
    context.update(get_user_context(request.user))
    
    return render(request, 'user_management/admin/student_list.html', context)


@login_required
def fix_admin_roles_view(request):
    if not request.user.is_superuser:
        messages.error(request, "Only superusers can access this page")
        return redirect('home')
    
    from apps.user_management.models import CustomUser
    
    superusers = CustomUser.objects.filter(is_superuser=True)
    fixed_users = []
    
    for user in superusers:
        if user.role != 'admin':
            user.role = 'admin'
            user.is_staff = True
            user.save()
            fixed_users.append(user.username)
    
    if fixed_users:
        messages.success(request, 'Fixed roles for: ' + ', '.join(fixed_users))
    else:
        messages.info(request, 'All admin users already have correct roles')
    
    return redirect('dashboard')
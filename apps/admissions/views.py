from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden
from .models import AdmissionForm, Course
from .forms import AdmissionFormForm, ApplicationStatusUpdateForm

def admission_home(request):
    """Landing page for admissions"""
    courses = Course.objects.filter(is_active=True)
    context = {
        'courses': courses,
        'total_courses': courses.count(),
    }
    return render(request, 'admissions/home.html', context)


def submit_form(request):
    """View for submitting admission application"""
    if request.method == 'POST':
        form = AdmissionFormForm(request.POST, request.FILES)
        if form.is_valid():
            email = form.cleaned_data['email']
            course = form.cleaned_data['course']
            
            # Check for rejected applications and delete them before saving new one
            rejected_apps = AdmissionForm.objects.filter(
                email=email,
                course=course,
                status='rejected'
            )
            
            if rejected_apps.exists():
                rejected_apps.delete()
                messages.info(
                    request,
                    'Your previous rejected application has been replaced with this new submission.'
                )
            
            admission = form.save(commit=False)
            
            # Link to user if logged in
            if request.user.is_authenticated:
                admission.user = request.user
            
            admission.save()
            
            messages.success(
                request, 
                f'Your admission application has been submitted successfully! '
                f'Your Application ID is: APP-{admission.id:05d}. '
                f'Please save this ID for future reference.'
            )
            
            return redirect('admissions:track_status', pk=admission.pk)
        else:
            # Show error message if form is invalid
            messages.error(
                request,
                'There was an error with your application. Please check the form below.'
            )
    else:
        # Pre-fill form if user is logged in
        initial_data = {}
        if request.user.is_authenticated:
            initial_data = {
                'email': request.user.email,
            }
            
            # Check if user has any pending or under review applications
            active_applications = AdmissionForm.objects.filter(
                user=request.user,
                status__in=['pending', 'under_review']
            )
            
            if active_applications.exists():
                messages.info(
                    request,
                    f'You have {active_applications.count()} application(s) under review. '
                    f'You can only apply for courses you haven\'t applied to yet.'
                )
            
            # Check for approved applications
            approved_count = AdmissionForm.objects.filter(
                user=request.user,
                status='approved'
            ).count()
            
            if approved_count > 0:
                messages.success(
                    request,
                    f'Congratulations! You have {approved_count} approved application(s). '
                    f'You cannot reapply for approved courses.'
                )
        
        form = AdmissionFormForm(initial=initial_data)
    
    context = {
        'form': form,
        'courses': Course.objects.filter(is_active=True)
    }
    return render(request, 'admissions/submit_form.html', context)


def track_status(request, pk):
    """Public view to track application status by ID"""
    application = get_object_or_404(AdmissionForm, pk=pk)
    
    context = {
        'application': application,
    }
    return render(request, 'admissions/track_status.html', context)


def track_status_by_email(request):
    """Track application by email and application ID"""
    application = None
    
    if request.method == 'POST':
        email = request.POST.get('email')
        app_id = request.POST.get('application_id')
        
        # Clean the application ID - remove 'APP-' prefix if present
        if app_id:
            app_id = app_id.strip().upper()
            # Remove 'APP-' prefix if it exists
            if app_id.startswith('APP-'):
                app_id = app_id.replace('APP-', '')
            # Remove any non-numeric characters
            app_id = ''.join(filter(str.isdigit, app_id))
        
        try:
            if app_id and email:
                application = AdmissionForm.objects.get(
                    id=int(app_id),
                    email=email
                )
                return redirect('admissions:track_status', pk=application.pk)
            else:
                messages.error(request, 'Please enter both Application ID and Email.')
        except ValueError:
            messages.error(
                request, 
                'Invalid Application ID format. Please enter only numbers (e.g., 1, 123).'
            )
        except AdmissionForm.DoesNotExist:
            messages.error(
                request, 
                'No application found with the provided details. '
                'Please check your Application ID and Email address.'
            )
    
    return render(request, 'admissions/track_by_email.html')


@login_required
def my_applications(request):
    """View for logged-in students to see their applications"""
    applications = AdmissionForm.objects.filter(user=request.user)
    
    # Pagination
    paginator = Paginator(applications, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'applications': page_obj,
        'total_applications': applications.count(),
    }
    return render(request, 'admissions/my_applications.html', context)


@login_required
def all_applications(request):
    """View for admin/staff to see all applications"""
    # Check permissions - Allow both staff and admin to VIEW
    if not hasattr(request.user, 'role') or request.user.role not in ['admin', 'staff']:
        messages.error(request, 'You do not have permission to view this page.')
        return redirect('home')
    
    # Get all applications
    applications = AdmissionForm.objects.select_related('course', 'user').all()
    
    # Filters
    status_filter = request.GET.get('status')
    course_filter = request.GET.get('course')
    search_query = request.GET.get('search')
    
    if status_filter and status_filter != 'all':
        applications = applications.filter(status=status_filter)
    
    if course_filter:
        applications = applications.filter(course_id=course_filter)
    
    if search_query:
        applications = applications.filter(
            Q(student_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query) |
            Q(id__icontains=search_query)
        )
    
    # Statistics
    stats = AdmissionForm.objects.aggregate(
        total=Count('id'),
        pending=Count('id', filter=Q(status='pending')),
        under_review=Count('id', filter=Q(status='under_review')),
        approved=Count('id', filter=Q(status='approved')),
        rejected=Count('id', filter=Q(status='rejected')),
    )
    
    # Pagination
    paginator = Paginator(applications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'applications': page_obj,
        'courses': Course.objects.all(),
        'stats': stats,
        'current_status': status_filter,
        'current_course': course_filter,
        'search_query': search_query,
        'user_role': request.user.role,
    }
    return render(request, 'admissions/all_applications.html', context)


@login_required
def application_detail(request, pk):
    """Detailed view of a single application for admin/staff"""
    # Check permissions - Allow both staff and admin to VIEW
    if not hasattr(request.user, 'role') or request.user.role not in ['admin', 'staff']:
        messages.error(request, 'You do not have permission to view this page.')
        return redirect('home')
    
    application = get_object_or_404(AdmissionForm, pk=pk)
    
    # Handle status update - ONLY ADMIN CAN UPDATE
    if request.method == 'POST':
        # Check if user is admin
        if request.user.role != 'admin':
            messages.error(request, 'Only administrators can update application status.')
            return HttpResponseForbidden("Only administrators can perform this action.")
        
        form = ApplicationStatusUpdateForm(request.POST, instance=application)
        if form.is_valid():
            updated_app = form.save(commit=False)
            updated_app.reviewed_by = request.user
            updated_app.save()
            
            messages.success(request, 'Application status updated successfully!')
            return redirect('admissions:application_detail', pk=pk)
    else:
        form = ApplicationStatusUpdateForm(instance=application)
    
    context = {
        'application': application,
        'form': form,
        'user_role': request.user.role,
    }
    return render(request, 'admissions/application_detail.html', context)


def course_list(request):
    """Public view to list all available courses"""
    courses = Course.objects.filter(is_active=True)
    
    context = {
        'courses': courses,
    }
    return render(request, 'admissions/course_list.html', context)


def course_detail(request, pk):
    """Public view for course details"""
    course = get_object_or_404(Course, pk=pk, is_active=True)
    
    context = {
        'course': course,
    }
    return render(request, 'admissions/course_detail.html', context)


@login_required
def delete_application(request, pk):
    """Allow users to delete their own application"""
    application = get_object_or_404(AdmissionForm, pk=pk)
    
    # Check if user owns this application or is admin/staff
    if request.user.is_authenticated:
        is_owner = (application.user == request.user) or (application.email == request.user.email)
        is_admin = hasattr(request.user, 'role') and request.user.role in ['admin', 'staff']
        
        if not (is_owner or is_admin):
            messages.error(request, 'You do not have permission to delete this application.')
            return redirect('admissions:my_applications')
    else:
        messages.error(request, 'Please login to delete your application.')
        return redirect('login')
    
    # Only allow deletion if status is 'pending' (not approved, rejected, or under review)
    if application.status == 'approved':
        messages.error(
            request,
            f'You cannot delete an APPROVED application. Your admission has been confirmed!'
        )
        return redirect('admissions:my_applications')
    
    if application.status == 'under_review':
        messages.warning(
            request,
            f'Your application is currently UNDER REVIEW. You cannot delete it at this time. '
            f'Please wait for the admin decision.'
        )
        return redirect('admissions:my_applications')
    
    # Allow deletion only for 'pending' status
    # 'rejected' applications can be deleted, but they'll be auto-deleted on reapplication
    if application.status not in ['pending', 'rejected']:
        messages.warning(
            request,
            f'You cannot delete an application with status: {application.get_status_display()}.'
        )
        return redirect('admissions:my_applications')
    
    if request.method == 'POST':
        app_id = application.id
        course_name = application.course.name
        application.delete()
        
        messages.success(
            request,
            f'Application {app_id} for {course_name} has been deleted successfully. '
            f'You can now submit a new application for this course.'
        )
        return redirect('admissions:my_applications')
    
    context = {
        'application': application,
    }
    return render(request, 'admissions/delete_confirm.html', context)


@login_required
def quick_approve(request, pk):
    """Quick approve an application - ADMIN ONLY"""
    # Check permissions - ONLY ADMIN CAN APPROVE
    if not hasattr(request.user, 'role') or request.user.role != 'admin':
        messages.error(request, 'Only administrators can approve applications.')
        return HttpResponseForbidden("Only administrators can perform this action.")
    
    application = get_object_or_404(AdmissionForm, pk=pk)
    
    if application.status == 'approved':
        messages.info(request, f'Application {application.id} is already approved.')
    else:
        application.status = 'approved'
        application.reviewed_by = request.user
        application.remarks = 'Approved by quick action'
        application.save()
        
        messages.success(
            request,
            f'Application {application.id} for {application.student_name} has been approved successfully!'
        )
    
    # Always redirect back to application detail page
    return redirect('admissions:application_detail', pk=pk)


@login_required
def quick_reject(request, pk):
    """Quick reject an application - ADMIN ONLY"""
    # Check permissions - ONLY ADMIN CAN REJECT
    if not hasattr(request.user, 'role') or request.user.role != 'admin':
        messages.error(request, 'Only administrators can reject applications.')
        return HttpResponseForbidden("Only administrators can perform this action.")
    
    application = get_object_or_404(AdmissionForm, pk=pk)
    
    if application.status == 'rejected':
        messages.info(request, f'Application {application.id} is already rejected.')
    else:
        application.status = 'rejected'
        application.reviewed_by = request.user
        application.remarks = 'Rejected by quick action'
        application.save()
        
        messages.warning(
            request,
            f'Application {application.id} for {application.student_name} has been rejected.'
        )
    
    # Always redirect back to application detail page
    return redirect('admissions:application_detail', pk=pk)
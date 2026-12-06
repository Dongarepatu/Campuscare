# apps/staff_management/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.contrib import messages
from .models import Staff
from .forms import StaffForm, StaffUserForm

User = get_user_model()

# Helper function to check if user is admin
def is_admin(user):
    """Check if user has admin privileges"""
    return user.role == 'admin' or user.is_superuser

@login_required
def staff_directory(request):
    """Staff directory view showing all staff members"""
    # Get staff members from Staff model (this ensures only staff with complete profiles)
    staff_members = Staff.objects.filter(
        is_active=True
    ).select_related('user').order_by('user__first_name', 'user__last_name')
    
    # Get admin users (users with admin role or superusers)
    admin_members = User.objects.filter(
        Q(role='admin') | Q(is_superuser=True),
        is_active=True
    ).exclude(
        # Exclude users that are already in staff members (to avoid duplicates)
        id__in=staff_members.values_list('user_id', flat=True)
    ).order_by('first_name', 'last_name')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        staff_members = staff_members.filter(
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(user__username__icontains=search_query) |
            Q(employee_id__icontains=search_query) |
            Q(department__icontains=search_query) |
            Q(position__icontains=search_query)
        )
        
        admin_members = admin_members.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(username__icontains=search_query)
        )
    
    context = {
        'staff_members': staff_members,
        'admin_members': admin_members,
        'total_staff': staff_members.count(),
        'total_admins': admin_members.count(),
        'search_query': search_query,
        'page_title': 'Staff Directory',
        'is_admin': is_admin(request.user),
    }
    
    return render(request, 'staff_management/staff_directory.html', context)

@login_required
@user_passes_test(is_admin)
def add_staff(request):
    """Add new staff member - Admin only"""
    if request.method == 'POST':
        user_form = StaffUserForm(request.POST)
        staff_form = StaffForm(request.POST)
        
        if user_form.is_valid() and staff_form.is_valid():
            try:
                # Create user account
                user = user_form.save(commit=False)
                user.role = 'staff'
                # Password is already set in user_form.save()
                user.save()
                
                # Create staff profile
                staff = staff_form.save(commit=False)
                staff.user = user
                staff.save()
                
                messages.success(request, f'Staff member {user.get_full_name()} has been added successfully.')
                return redirect('staff_management:staff_directory')
            except Exception as e:
                messages.error(request, f'Error: {str(e)}')
        else:
            # Debug output
            print("User Form Errors:", user_form.errors)
            print("Staff Form Errors:", staff_form.errors)
            messages.error(request, 'Please correct the errors below.')
    else:
        user_form = StaffUserForm()
        staff_form = StaffForm()
    
    context = {
        'user_form': user_form,
        'staff_form': staff_form,
        'page_title': 'Add Staff Member',
        'is_admin': is_admin(request.user),
    }
    
    return render(request, 'staff_management/add_staff.html', context)

@login_required
@user_passes_test(is_admin)
def edit_staff(request, staff_id):
    """Edit staff member details - Admin only"""
    staff = get_object_or_404(Staff, id=staff_id)
    user = staff.user
    
    if request.method == 'POST':
        user_form = StaffUserForm(request.POST, instance=user)
        staff_form = StaffForm(request.POST, instance=staff)
        
        if user_form.is_valid() and staff_form.is_valid():
            # Update user account
            user = user_form.save(commit=False)
            if user_form.cleaned_data.get('password'):
                user.set_password(user_form.cleaned_data['password'])
            user.save()
            
            # Update staff profile
            staff_form.save()
            
            messages.success(request, f'Staff member {user.get_full_name()} has been updated successfully.')
            return redirect('staff_management:staff_directory')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        user_form = StaffUserForm(instance=user)
        # Make password optional for editing
        user_form.fields['password'].required = False
        user_form.fields['confirm_password'].required = False
        staff_form = StaffForm(instance=staff)
    
    context = {
        'user_form': user_form,
        'staff_form': staff_form,
        'staff_member': staff,
        'page_title': 'Edit Staff Member',
        'is_admin': is_admin(request.user),
    }
    
    return render(request, 'staff_management/edit_staff.html', context)

@login_required
@user_passes_test(is_admin)
def delete_staff(request, staff_id):
    """Delete staff member - Admin only"""
    staff = get_object_or_404(Staff, id=staff_id)
    user = staff.user
    staff_name = user.get_full_name()
    
    if request.method == 'POST':
        # Soft delete (deactivate only)
        user.is_active = False
        user.save()
        staff.is_active = False
        staff.save()
        
        messages.success(request, f'Staff member {staff_name} has been deactivated successfully.')
        return redirect('staff_management:staff_directory')
    
    context = {
        'staff_member': staff,
        'staff_name': staff_name,
        'page_title': 'Delete Staff Member',
        'is_admin': is_admin(request.user),
    }
    
    return render(request, 'staff_management/delete_staff.html', context)

@login_required
def view_students(request):
    """View all registered students - for staff use"""
    # Check if user is staff or admin
    if not (request.user.role in ['staff', 'admin'] or request.user.is_superuser):
        messages.error(request, "You don't have permission to view this page.")
        return redirect('dashboard')
    
    students = User.objects.filter(role='student', is_active=True).order_by('-date_joined')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        students = students.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(username__icontains=search_query)
        )
    
    context = {
        'students': students,
        'total_students': students.count(),
        'search_query': search_query,
        'page_title': 'Student List',
        'is_admin': is_admin(request.user),
    }
    
    return render(request, 'staff_management/view_students.html', context)

@login_required
def leave_management(request):
    """Leave management for staff"""
    # Check if user is staff
    if request.user.role != 'staff' and not request.user.is_superuser:
        messages.error(request, "Only staff members can access leave management.")
        return redirect('dashboard')
    
    context = {
        'page_title': 'Leave Management',
        'is_admin': is_admin(request.user),
    }
    
    return render(request, 'staff_management/leave_management.html', context)
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required


def home(request):
    """Landing page"""
    if request.user.is_authenticated:
        return render(request, 'home.html')
    return render(request, 'home.html')


def dashboard(request):
    """User dashboard after login"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    context = {
        'user': request.user,
    }
    
    # Role-based dashboard
    if request.user.role == 'admin':
        return render(request, 'dashboard/admin_dashboard.html', context)
    elif request.user.role == 'staff':
        return render(request, 'dashboard/staff_dashboard.html', context)
    elif request.user.role == 'student':
        return render(request, 'dashboard/student_dashboard.html', context)
    
    return render(request, 'dashboard/dashboard.html', context)
# apps/student_info/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404, HttpResponse
import os
from datetime import date

# REMOVE THIS IMPORT - models don't exist in user_management
# from apps.user_management.models import AdmissionDocument, AdmissionApplication

@login_required
def view_profile(request):
    # Import from correct location
    try:
        from apps.admissions.models import StudentProfile
    except ImportError:
        from apps.user_management.models import StudentProfile
    
    try:
        profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        profile = None
    
    return render(request, 'student_info/view_profile.html', {'profile': profile})


@login_required
def attendance_report(request):
    # Import here to avoid circular import
    from .models import Attendance
    
    if request.user.role != 'student':
        messages.error(request, 'Access denied. This page is for students only.')
        return redirect('user_management:dashboard')
    
    # Get attendance records for the current student
    attendance = Attendance.objects.filter(student=request.user).order_by('-date')
    
    # Calculate attendance statistics
    total_classes = attendance.count()
    present_count = attendance.filter(status=True).count()
    absent_count = total_classes - present_count
    
    # Calculate percentage (handle division by zero)
    if total_classes > 0:
        percentage = round((present_count / total_classes) * 100, 2)
    else:
        percentage = 0
    
    context = {
        'attendance': attendance,
        'total_classes': total_classes,
        'present_count': present_count,
        'absent_count': absent_count,
        'percentage': percentage,
    }
    
    return render(request, 'student_info/attendance_report.html', context)


@login_required
def student_dashboard(request):
    if request.user.role != 'student':
        messages.error(request, 'Access denied. This page is for students only.')
        return redirect('user_management:dashboard')
    
    # Get attendance stats
    from .models import Attendance
    attendance = Attendance.objects.filter(student=request.user)
    total_classes = attendance.count()
    present_count = attendance.filter(status=True).count()
    
    if total_classes > 0:
        attendance_percentage = round((present_count / total_classes) * 100, 2)
    else:
        attendance_percentage = 0
    
    context = {
        'user': request.user,
        'total_classes': total_classes,
        'present_count': present_count,
        'attendance_percentage': attendance_percentage,
    }
    return render(request, 'student_info/student_dashboard.html', context)


@login_required
def admissions_view(request):
    """Display admissions page with document status"""
    # Try to import from correct location
    try:
        from apps.admissions.models import AdmissionDocument, AdmissionApplication
    except ImportError:
        # If models don't exist, show error message
        messages.error(request, 'Admission system is not available.')
        return redirect('student_info:student_dashboard')
    
    # Check if user has an admission application
    try:
        admission_app = AdmissionApplication.objects.get(student=request.user)
        # Get all documents for this admission application
        documents = AdmissionDocument.objects.filter(admission=admission_app)
    except AdmissionApplication.DoesNotExist:
        # No admission application yet
        admission_app = None
        documents = []
    
    # Create a dictionary for easy lookup by document_type
    docs_dict = {}
    for doc in documents:
        docs_dict[doc.document_type] = doc
    
    # Define all document types with their display info
    document_list = [
        {
            'type': 'admission_form',
            'name': 'Admission Form',
            'icon': 'fas fa-file-pdf',
            'document': docs_dict.get('admission_form'),
            'has_document': 'admission_form' in docs_dict,
        },
        {
            'type': 'id_proof',
            'name': 'ID Proof',
            'icon': 'fas fa-file-pdf',
            'document': docs_dict.get('id_proof'),
            'has_document': 'id_proof' in docs_dict,
        },
        {
            'type': 'certificates',
            'name': 'Previous Certificates',
            'icon': 'fas fa-file-pdf',
            'document': docs_dict.get('certificates'),
            'has_document': 'certificates' in docs_dict,
        },
        {
            'type': 'photo',
            'name': 'Passport Photo',
            'icon': 'fas fa-file-image',
            'document': docs_dict.get('photo'),
            'has_document': 'photo' in docs_dict,
        },
    ]
    
    context = {
        'user': request.user,
        'admission_app': admission_app,
        'document_list': document_list,
        'documents': documents,
    }
    return render(request, 'student_info/admissions.html', context)  # Changed template path


@login_required
def apply_admission_form(request):
    """Complete admission form for new students"""
    # Try to import from correct location
    try:
        from apps.admissions.models import AdmissionDocument, AdmissionApplication
    except ImportError:
        messages.error(request, 'Admission system is not available.')
        return redirect('student_info:admissions')
    
    if request.method == 'POST':
        try:
            # Create AdmissionApplication
            admission_app = AdmissionApplication.objects.create(
                student=request.user,
                course_applied=request.POST.get('course'),
                previous_qualification=f"{request.POST.get('hsc_college')} - {request.POST.get('hsc_year')}",
                previous_institution=request.POST.get('hsc_college'),
                year_of_passing=int(request.POST.get('hsc_year', 2024)),
                total_marks=int(request.POST.get('hsc_marks', 0)),
            )
            
            # Upload photo
            if 'photo' in request.FILES:
                AdmissionDocument.objects.create(
                    admission=admission_app,
                    document_type='photo',
                    document_file=request.FILES['photo']
                )
            
            # Upload SSC marksheet
            if 'ssc_marksheet' in request.FILES:
                AdmissionDocument.objects.create(
                    admission=admission_app,
                    document_type='marksheet',
                    document_file=request.FILES['ssc_marksheet']
                )
            
            # Upload HSC marksheet
            if 'hsc_marksheet' in request.FILES:
                AdmissionDocument.objects.create(
                    admission=admission_app,
                    document_type='transfer_certificate',
                    document_file=request.FILES['hsc_marksheet']
                )
            
            # Upload leaving certificate
            if 'leaving_certificate' in request.FILES:
                AdmissionDocument.objects.create(
                    admission=admission_app,
                    document_type='certificates',
                    document_file=request.FILES['leaving_certificate']
                )
            
            # Upload Aadhar card
            if 'aadhar_card' in request.FILES:
                AdmissionDocument.objects.create(
                    admission=admission_app,
                    document_type='id_proof',
                    document_file=request.FILES['aadhar_card']
                )
            
            messages.success(request, 'Admission application submitted successfully!')
            return redirect('student_info:admissions')
            
        except Exception as e:
            messages.error(request, f'Error submitting application: {str(e)}')
    
    context = {
        'today': date.today()
    }
    return render(request, 'student_info/admission_form.html', context)


@login_required
def upload_document(request, doc_type):
    """Handle document upload"""
    # Try to import from correct location
    try:
        from apps.admissions.models import AdmissionDocument, AdmissionApplication
    except ImportError:
        messages.error(request, 'Admission system is not available.')
        return redirect('student_info:admissions')
    
    # Validate document type
    valid_types = ['admission_form', 'id_proof', 'certificates', 'photo']
    if doc_type not in valid_types:
        messages.error(request, 'Invalid document type')
        return redirect('student_info:admissions')
    
    # Check if user has an admission application
    try:
        admission_app = AdmissionApplication.objects.get(student=request.user)
    except AdmissionApplication.DoesNotExist:
        messages.error(request, 'Please complete your admission application first.')
        return redirect('student_info:admissions')
    
    if request.method == 'POST' and request.FILES.get('document'):
        document_file = request.FILES['document']
        
        # Check file size (max 5MB)
        if document_file.size > 5 * 1024 * 1024:
            messages.error(request, 'File size must be less than 5MB')
            return redirect('student_info:admissions')
        
        # Check file type
        allowed_extensions = ['.pdf', '.jpg', '.jpeg', '.png']
        ext = os.path.splitext(document_file.name)[1].lower()
        if ext not in allowed_extensions:
            messages.error(request, 'Only PDF, JPG, and PNG files are allowed')
            return redirect('student_info:admissions')
        
        try:
            # Create or update document
            document, created = AdmissionDocument.objects.update_or_create(
                admission=admission_app,
                document_type=doc_type,
                defaults={
                    'document_file': document_file
                }
            )
            
            if created:
                messages.success(request, f'Document uploaded successfully!')
            else:
                messages.success(request, f'Document updated successfully!')
                
        except Exception as e:
            messages.error(request, f'Error uploading document: {str(e)}')
        
        return redirect('student_info:admissions')
    
    messages.error(request, 'No file selected')
    return redirect('student_info:admissions')


@login_required
def download_document(request, doc_type):
    """Handle document download"""
    try:
        from apps.admissions.models import AdmissionDocument, AdmissionApplication
    except ImportError:
        messages.error(request, 'Admission system is not available.')
        return redirect('student_info:admissions')
    
    try:
        # Get the user's admission application
        admission_app = AdmissionApplication.objects.get(student=request.user)
        
        # Get the document
        document = AdmissionDocument.objects.get(
            admission=admission_app,
            document_type=doc_type
        )
        
        # Check if file exists
        file_path = document.document_file.path
        if os.path.exists(file_path):
            # Open and return the file
            file_handle = open(file_path, 'rb')
            response = FileResponse(file_handle)
            
            # Set the content type based on file extension
            ext = os.path.splitext(document.document_file.name)[1].lower()
            if ext == '.pdf':
                response['Content-Type'] = 'application/pdf'
            elif ext in ['.jpg', '.jpeg']:
                response['Content-Type'] = 'image/jpeg'
            elif ext == '.png':
                response['Content-Type'] = 'image/png'
            
            # Set filename for download
            filename = f"{doc_type}_{request.user.username}{ext}"
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            return response
        else:
            messages.error(request, 'File not found on server')
            return redirect('student_info:admissions')
            
    except AdmissionApplication.DoesNotExist:
        messages.error(request, 'No admission application found.')
        return redirect('student_info:admissions')
    except AdmissionDocument.DoesNotExist:
        messages.error(request, 'Document not found. Please upload it first.')
        return redirect('student_info:admissions')
    except Exception as e:
        messages.error(request, f'Error downloading document: {str(e)}')
        return redirect('student_info:admissions')


@login_required
def print_admission_card(request):
    """Generate admission card for printing"""
    try:
        from apps.admissions.models import AdmissionDocument, AdmissionApplication
    except ImportError:
        messages.error(request, 'Admission system is not available.')
        return redirect('student_info:admissions')
    
    try:
        # Get the user's admission application
        admission_app = AdmissionApplication.objects.get(student=request.user)
        
        # Get document statistics
        total_docs = 4  # Total required documents
        uploaded_docs = AdmissionDocument.objects.filter(admission=admission_app).count()
        
        context = {
            'user': request.user,
            'admission_app': admission_app,
            'total_docs': total_docs,
            'uploaded_docs': uploaded_docs,
        }
        return render(request, 'student_info/admission_card.html', context)  # Changed template path
    except AdmissionApplication.DoesNotExist:
        messages.error(request, 'No admission application found.')
        return redirect('student_info:admissions')
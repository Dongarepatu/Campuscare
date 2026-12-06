from django import forms
from .models import AdmissionForm, Course
from datetime import date

class AdmissionFormForm(forms.ModelForm):
    """Form for submitting admission applications"""
    
    class Meta:
        model = AdmissionForm
        fields = [
            'student_name', 'father_name', 'mother_name', 'date_of_birth', 'gender',
            'email', 'phone', 'alternate_phone', 'address', 'city', 'state', 'pincode',
            'course', 'previous_qualification', 'board_university', 'passing_year', 'marks_obtained'
        ]
        
        widgets = {
            'student_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name'
            }),
            'father_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Enter father's name"
            }),
            'mother_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Enter mother's name"
            }),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'gender': forms.Select(attrs={
                'class': 'form-select'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'your.email@example.com'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+91 XXXXXXXXXX'
            }),
            'alternate_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+91 XXXXXXXXXX (Optional)'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter your complete address'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'City'
            }),
            'state': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'State'
            }),
            'pincode': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Pincode'
            }),
            'course': forms.Select(attrs={
                'class': 'form-select'
            }),
            'previous_qualification': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 12th Science, B.Sc.'
            }),
            'board_university': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., CBSE, State Board'
            }),
            'passing_year': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'YYYY'
            }),
            'marks_obtained': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter percentage (e.g., 85.5)',
                'step': '0.01'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter only active courses
        self.fields['course'].queryset = Course.objects.filter(is_active=True)
        
        # Mark required fields
        for field_name, field in self.fields.items():
            if field.required:
                field.label = f"{field.label} *"
    
    def clean_date_of_birth(self):
        """Validate date of birth"""
        dob = self.cleaned_data.get('date_of_birth')
        if dob:
            today = date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            if age < 15:
                raise forms.ValidationError("You must be at least 15 years old to apply.")
            if age > 50:
                raise forms.ValidationError("Please enter a valid date of birth.")
        return dob
    
    def clean_phone(self):
        """Validate phone number"""
        phone = self.cleaned_data.get('phone')
        if phone:
            # Remove spaces and special characters
            phone = phone.replace(' ', '').replace('-', '').replace('+', '')
            if not phone.isdigit():
                raise forms.ValidationError("Phone number should contain only digits.")
            if len(phone) < 10:
                raise forms.ValidationError("Phone number should be at least 10 digits.")
        return phone
    
    def clean_marks_obtained(self):
        """Validate marks/percentage"""
        marks = self.cleaned_data.get('marks_obtained')
        if marks:
            if marks < 0 or marks > 100:
                raise forms.ValidationError("Marks should be between 0 and 100.")
        return marks
    
    def clean_passing_year(self):
        """Validate passing year"""
        year = self.cleaned_data.get('passing_year')
        current_year = date.today().year
        if year:
            if year < 1980:
                raise forms.ValidationError("Please enter a valid year.")
            if year > current_year:
                raise forms.ValidationError("Passing year cannot be in the future.")
        return year
    
    def clean(self):
        """Check for duplicate applications"""
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        course = cleaned_data.get('course')
        
        if email and course:
            # Check if this email has already applied for this course
            existing = AdmissionForm.objects.filter(
                email=email,
                course=course
            ).exclude(pk=self.instance.pk if self.instance.pk else None)
            
            if existing.exists():
                # Get the latest application
                latest_app = existing.order_by('-application_date').first()
                
                # Allow resubmission only if status is 'rejected'
                if latest_app.status == 'approved':
                    raise forms.ValidationError(
                        f"Your application for {course.name} has already been APPROVED. "
                        f"You cannot apply for the same course again."
                    )
                elif latest_app.status == 'under_review':
                    raise forms.ValidationError(
                        f"Your application for {course.name} is currently UNDER REVIEW. "
                        f"Please wait for the result. Application ID: APP-{latest_app.id:05d}"
                    )
                elif latest_app.status == 'pending':
                    raise forms.ValidationError(
                        f"You already have a PENDING application for {course.name}. "
                        f"Application ID: APP-{latest_app.id:05d}. "
                        f"Please wait for admin review or delete your previous application to reapply."
                    )
                elif latest_app.status == 'rejected':
                    # Allow resubmission - delete the old rejected application
                    # This happens automatically when new form is saved
                    pass
        
        return cleaned_data


class ApplicationStatusUpdateForm(forms.ModelForm):
    """Form for admin to update application status"""
    
    class Meta:
        model = AdmissionForm
        fields = ['status', 'remarks']
        
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter remarks or feedback for the applicant...'
            }),
        }
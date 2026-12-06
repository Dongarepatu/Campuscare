# apps/library/forms.py
from django import forms
from django.utils import timezone
from datetime import datetime, date, timedelta
from .models import SeatBooking, LibraryHour, LibrarySeat


class SeatBookingForm(forms.ModelForm):
    class Meta:
        model = SeatBooking
        fields = ['student_name', 'student_class', 'roll_number', 'seat', 'date', 
                  'start_time', 'end_time', 'booking_type', 'purpose', 'book_taken']
        widgets = {
            'student_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name'
            }),
            'student_class': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Computer Science - Year 3'
            }),
            'roll_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., CS2021001'
            }),
            'seat': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'min': date.today().isoformat()
            }),
            'start_time': forms.TimeInput(attrs={
                'type': 'time',
                'class': 'form-control'
            }),
            'end_time': forms.TimeInput(attrs={
                'type': 'time',
                'class': 'form-control'
            }),
            'booking_type': forms.Select(attrs={'class': 'form-select'}),
            'purpose': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control',
                'placeholder': 'Brief description of your study purpose'
            }),
            'book_taken': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Book title (if borrowing)'
            }),
        }
        labels = {
            'student_name': 'Full Name',
            'student_class': 'Class/Program',
            'roll_number': 'Roll Number',
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Auto-populate student information if user is logged in
        if self.user and not self.instance.pk:
            # Try to get user's full name
            if hasattr(self.user, 'get_full_name'):
                self.fields['student_name'].initial = self.user.get_full_name() or self.user.username
            
            # Try to get class and roll number from profile
            if hasattr(self.user, 'profile'):
                if hasattr(self.user.profile, 'student_class'):
                    self.fields['student_class'].initial = self.user.profile.student_class
                if hasattr(self.user.profile, 'roll_number'):
                    self.fields['roll_number'].initial = self.user.profile.roll_number
        
        # Set min date to today
        self.fields['date'].widget.attrs['min'] = date.today().isoformat()
        
        # Limit date selection to next 7 days
        max_date = date.today() + timedelta(days=7)
        self.fields['date'].widget.attrs['max'] = max_date.isoformat()
        
        # Filter seats to only available ones
        self.fields['seat'].queryset = self.fields['seat'].queryset.filter(
            is_available=True
        )
    
    def clean_student_name(self):
        name = self.cleaned_data.get('student_name', '').strip()
        if not name:
            raise forms.ValidationError("Student name is required.")
        return name
    
    def clean_student_class(self):
        student_class = self.cleaned_data.get('student_class', '').strip()
        if not student_class:
            raise forms.ValidationError("Class/Program is required.")
        return student_class
    
    def clean_roll_number(self):
        roll = self.cleaned_data.get('roll_number', '').strip()
        if not roll:
            raise forms.ValidationError("Roll number is required.")
        return roll
    
    # apps/library/forms.py - IN THE SeatBookingForm class, IN THE clean() method

def clean(self):
    cleaned_data = super().clean()
    booking_date = cleaned_data.get('date')
    start_time = cleaned_data.get('start_time')
    end_time = cleaned_data.get('end_time')
    seat = cleaned_data.get('seat')
    
    if not all([booking_date, start_time, end_time, seat]):
        return cleaned_data
    
    # Check if booking date is not in the past
    if booking_date < date.today():
        raise forms.ValidationError("Cannot book for past dates.")
    
    # Check if end time is after start time
    if end_time <= start_time:
        raise forms.ValidationError("End time must be after start time.")
    
    # Check duration (max 4 hours)
    start_dt = datetime.combine(date.today(), start_time)
    end_dt = datetime.combine(date.today(), end_time)
    duration = (end_dt - start_dt).seconds / 3600
    
    if duration > 4:
        raise forms.ValidationError("Maximum booking duration is 4 hours.")
    
    if duration < 0.5:
        raise forms.ValidationError("Minimum booking duration is 30 minutes.")
    
    # Check if within library hours
    if booking_date:
        library_hour = LibraryHour.objects.filter(
            day_of_week=booking_date.weekday()
        ).first()
        
        if library_hour and not library_hour.is_closed:
            if start_time < library_hour.opening_time:
                raise forms.ValidationError(
                    f"Library opens at {library_hour.opening_time.strftime('%H:%M')}"
                )
            if end_time > library_hour.closing_time:
                raise forms.ValidationError(
                    f"Library closes at {library_hour.closing_time.strftime('%H:%M')}"
                )
        elif library_hour and library_hour.is_closed:
            raise forms.ValidationError("Library is closed on this day.")
    
    # === ADD THIS SECTION HERE ===
    # Check for overlapping bookings
    if seat and booking_date:
        overlapping = SeatBooking.objects.filter(
            seat=seat,
            date=booking_date,
            start_time__lt=end_time,
            end_time__gt=start_time,
            status__in=['BOOKED', 'CHECKED_IN']
        )
        
        if self.instance and self.instance.pk:
            overlapping = overlapping.exclude(pk=self.instance.pk)
        
        if overlapping.exists():
            # Get details of the conflicting booking
            conflict = overlapping.first()
            # Show seat number in the error
            raise forms.ValidationError(
                f"Seat {seat.seat_number} is already booked from "
                f"{conflict.start_time.strftime('%I:%M %p')} to {conflict.end_time.strftime('%I:%M %p')}. "
                "Please choose a different seat or time."
            )
    # === END OF ADDED SECTION ===
    
    return cleaned_data


class LibraryHourForm(forms.ModelForm):
    class Meta:
        model = LibraryHour
        fields = ['day_of_week', 'opening_time', 'closing_time', 'is_closed']
        widgets = {
            'opening_time': forms.TimeInput(attrs={'type': 'time'}),
            'closing_time': forms.TimeInput(attrs={'type': 'time'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        opening_time = cleaned_data.get('opening_time')
        closing_time = cleaned_data.get('closing_time')
        is_closed = cleaned_data.get('is_closed')
        
        if not is_closed and opening_time and closing_time:
            if opening_time >= closing_time:
                raise forms.ValidationError("Opening time must be before closing time.")
            
            opening_dt = datetime.combine(date.today(), opening_time)
            closing_dt = datetime.combine(date.today(), closing_time)
            duration = (closing_dt - opening_dt).seconds / 3600
            
            if duration < 1:
                raise forms.ValidationError("Library must be open for at least 1 hour.")
        
        return cleaned_data


class LibrarySeatForm(forms.ModelForm):
    class Meta:
        model = LibrarySeat
        fields = ['seat_number', 'seat_type', 'is_available']
        widgets = {
            'seat_number': forms.TextInput(attrs={'placeholder': 'e.g., A-01, B-12'}),
        }
    
    def clean_seat_number(self):
        seat_number = self.cleaned_data['seat_number'].strip().upper()
        instance = getattr(self, 'instance', None)
        
        if instance and instance.pk:
            if LibrarySeat.objects.filter(seat_number=seat_number).exclude(pk=instance.pk).exists():
                raise forms.ValidationError("A seat with this number already exists.")
        else:
            if LibrarySeat.objects.filter(seat_number=seat_number).exists():
                raise forms.ValidationError("A seat with this number already exists.")
        
        return seat_number
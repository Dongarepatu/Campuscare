# apps/library/views.py - UPDATED for real-time dashboard
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q, Count
from datetime import  date,datetime, timedelta
import json

from .models import LibrarySeat, SeatBooking, LibraryLog, LibraryHour
from .forms import SeatBookingForm

from django.contrib.auth import get_user_model
User = get_user_model()


@login_required
def profile_view(request):
    """User profile view"""
    user = request.user
    
    # Get user statistics
    total_bookings = SeatBooking.objects.filter(student=user).count()
    active_bookings = SeatBooking.objects.filter(
        student=user,
        status__in=['BOOKED', 'CHECKED_IN'],
        date__gte=date.today()
    ).count()
    
    context = {
        'user': user,
        'total_bookings': total_bookings,
        'active_bookings': active_bookings,
    }
    return render(request, 'library/registration/profile.html', context)


def logout_view(request):
    """Logout view"""
    from django.contrib.auth import logout
    logout(request)
    messages.success(request, 'You have been successfully logged out.')
    return redirect('login')

@login_required
def library_dashboard(request):
    """Main library dashboard with REAL-TIME data"""
    today = date.today()
    now = timezone.now()
    
    # Get user's ACTIVE bookings (both booked and checked-in) for TODAY and FUTURE
    user_bookings = SeatBooking.objects.filter(
        student=request.user,
        status__in=['BOOKED', 'CHECKED_IN'],
        date__gte=today  # Today and future dates only
    ).select_related('seat').order_by('date', 'start_time')[:5]
    
    # Get available seats count - REAL-TIME
    total_seats = LibrarySeat.objects.filter(is_available=True).count()
    
    # Get currently booked seat IDs for today
    today_booked_seats = SeatBooking.objects.filter(
        date=today,
        status__in=['BOOKED', 'CHECKED_IN']
    ).values_list('seat_id', flat=True).distinct()
    
    # Available seats = seats marked available AND not in today's bookings
    available_seats = LibrarySeat.objects.filter(
        is_available=True
    ).exclude(
        id__in=today_booked_seats
    ).count()
    
    # Today's bookings count - ACTIVE only
    today_bookings = SeatBooking.objects.filter(
        date=today,
        status__in=['BOOKED', 'CHECKED_IN']
    ).count()
    
    # Active bookings count (for "Active Bookings" card on main dashboard)
    active_bookings_count = user_bookings.count()
    
    context = {
        'user_bookings': user_bookings,
        'total_seats': total_seats,
        'available_seats': available_seats,
        'today_bookings': today_bookings,
        'today': today,
        'bookings': user_bookings,  # For main dashboard compatibility
        'active_bookings_count': active_bookings_count,
    }
    return render(request, 'library/dashboard.html', context)


@login_required
def seat_availability(request):
    """Show available seats with filtering options"""
    today = date.today()
    current_time = datetime.now().time()
    
    # Get filter parameters
    date_filter = request.GET.get('date', today.isoformat())
    seat_type_filter = request.GET.get('seat_type', '')
    time_slot = request.GET.get('time_slot', '')
    
    try:
        selected_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
    except:
        selected_date = today
    
    # Get ACTIVE bookings for selected date
    bookings = SeatBooking.objects.filter(
        date=selected_date,
        status__in=['BOOKED', 'CHECKED_IN']  # Only active statuses
    )
    
    # Determine booked seat IDs based on time slot
    booked_seat_ids = []
    if time_slot:
        try:
            start_time = datetime.strptime(time_slot, '%H:%M').time()
            end_time = (datetime.combine(date.today(), start_time) + timedelta(hours=2)).time()
            
            bookings_at_time = bookings.filter(
                Q(start_time__lt=end_time, end_time__gt=start_time)
            )
            booked_seat_ids = list(bookings_at_time.values_list('seat_id', flat=True))
        except:
            pass
    else:
        # If no time slot selected, show all booked seats for the day
        booked_seat_ids = list(bookings.values_list('seat_id', flat=True))
    
    # Start with all seats
    seats = LibrarySeat.objects.filter(is_available=True)
    
    # Get seats with proper ordering
    if seat_type_filter:
        # Show filtered type first, then others
        filtered_seats = seats.filter(seat_type=seat_type_filter).order_by('seat_number')
        other_seats = seats.exclude(seat_type=seat_type_filter).order_by('seat_type', 'seat_number')
        seats = list(filtered_seats) + list(other_seats)
    else:
        # Show all seats ordered by type and number
        seats = seats.order_by('seat_type', 'seat_number')
    
    # Get library hours for selected day
    library_hours = None
    try:
        library_hours = LibraryHour.objects.filter(day_of_week=selected_date.weekday()).first()
    except:
        pass
    
    # Calculate statistics - properly exclude booked seats
    total_seats = LibrarySeat.objects.filter(is_available=True).count()
    
    # Available seats = seats marked as available AND not in booked list
    available_seats_count = LibrarySeat.objects.filter(
        is_available=True
    ).exclude(
        id__in=booked_seat_ids
    ).count()
    
    booked_seats_count = len(booked_seat_ids)
    
    utilization_rate = 0
    if total_seats > 0:
        utilization_rate = round((booked_seats_count / total_seats) * 100, 1)
    active_booking = SeatBooking.objects.filter(
        student=request.user,
        date__gte=today,
        status__in=['BOOKED', 'CHECKED_IN']
    ).first()
    context = {
        'seats': seats,
        'selected_date': selected_date,
        'seat_type': seat_type_filter,
        'time_slot': time_slot,
        'bookings': bookings,
        'booked_seat_ids': booked_seat_ids,
        'library_hours': library_hours,
        'today': today,
        'active_booking': active_booking, # Pass the whole object
        'has_active_booking': bool(active_booking),
        'statistics': {
            'total_seats': total_seats,
            'available_seats': available_seats_count,
            'booked_seats': booked_seats_count,
            'utilization_rate': utilization_rate,
        },
        'time_slots': [
            '08:00', '10:00', '12:00', '14:00', '16:00', '18:00'
        ]
    }
    return render(request, 'library/seat_availability.html', context)


@login_required
def my_bookings(request):
    """View user's current and past bookings"""
    today = date.today()
    current_time = datetime.now().time()
    
    # CURRENT bookings - Today and future dates with ACTIVE statuses
    current_bookings = SeatBooking.objects.filter(
        student=request.user,
        status__in=['BOOKED', 'CHECKED_IN'],
        date__gte=today
    ).select_related('seat').order_by('date', 'start_time')
    
    # PAST bookings - Completed, cancelled, no-show, or past dates
    past_bookings = SeatBooking.objects.filter(
        student=request.user
    ).filter(
        Q(status__in=['CHECKED_OUT', 'CANCELLED', 'NO_SHOW']) |
        Q(date__lt=today)
    ).select_related('seat').order_by('-date', '-start_time')[:20]
    
    context = {
        'current_bookings': current_bookings,
        'past_bookings': past_bookings,
        'today': today,
        'current_time': current_time,
    }
    return render(request, 'library/my_bookings.html', context)


@login_required
def book_seat(request):
    """Book a specific seat"""
    if request.method == 'POST':
        form = SeatBookingForm(request.POST, user=request.user)
        
        if form.is_valid():
            # Get form data
            booking_date = form.cleaned_data.get('date')
            start_time = form.cleaned_data.get('start_time')
            end_time = form.cleaned_data.get('end_time')
            seat = form.cleaned_data.get('seat')
            
            # Check if seat is available for the requested time
            conflicting_bookings = SeatBooking.objects.filter(
                seat=seat,
                date=booking_date,
                start_time__lt=end_time,
                end_time__gt=start_time,
                status__in=['BOOKED', 'CHECKED_IN']  # Only check active bookings
            )
            
            if conflicting_bookings.exists():
                conflict = conflicting_bookings.first()
                messages.error(
                    request, 
                    f'Seat {seat.seat_number} is already booked from '
                    f'{conflict.start_time.strftime("%I:%M %p")} to {conflict.end_time.strftime("%I:%M %p")}. '
                    'Please choose a different seat or time.'
                )
                return render(request, 'library/booking.html', {'form': form})
            
            # Check if user already has an active booking for TODAY or FUTURE
            today = date.today()
            existing_active_bookings = SeatBooking.objects.filter(
                student=request.user,
                date__gte=today,
                status__in=['BOOKED', 'CHECKED_IN']  # Only active bookings
            )
            
            if existing_active_bookings.exists():
                active_booking = existing_active_bookings.first()
                booking_date_str = active_booking.date.strftime("%b %d")
                
                messages.error(
                    request, 
                    f'You already have an active booking for Seat {active_booking.seat.seat_number} '
                    f'on {booking_date_str} at {active_booking.start_time.strftime("%I:%M %p")}. '
                    f'Please complete or cancel your current booking before making a new one.'
                )
                return redirect('library:my_bookings')
            
            # Create the booking
            booking = form.save(commit=False)
            booking.student = request.user
            booking.status = 'BOOKED'
            
            # Save the booking
            booking.save()
            
            # Log the booking
            LibraryLog.objects.create(
                student=request.user,
                seat_number=booking.seat.seat_number,
                action='BOOK',
                details=json.dumps({
                    'booking_id': str(booking.booking_id),
                    'date': str(booking.date),
                    'time': f"{booking.start_time} - {booking.end_time}",
                    'student_name': booking.student_name,
                    'class': booking.student_class,
                    'roll': booking.roll_number
                })
            )
            
            messages.success(
                request, 
                f'Seat {booking.seat.seat_number} booked successfully! '
                f'Check-in from {booking.start_time.strftime("%I:%M %p")} on {booking.date.strftime("%b %d")}.'
            )
            return redirect('library:my_bookings')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        seat_id = request.GET.get('seat_id')
        date_param = request.GET.get('date')
        time_param = request.GET.get('time')
        
        initial = {}
        
        if seat_id:
            try:
                seat = LibrarySeat.objects.get(id=seat_id)
                initial['seat'] = seat
            except LibrarySeat.DoesNotExist:
                pass
        
        if date_param:
            try:
                initial['date'] = datetime.strptime(date_param, '%Y-%m-%d').date()
            except:
                pass
        
        if time_param:
            try:
                start_time = datetime.strptime(time_param, '%H:%M').time()
                initial['start_time'] = start_time
                end_datetime = datetime.combine(date.today(), start_time) + timedelta(hours=2)
                initial['end_time'] = end_datetime.time()
            except:
                pass
        
        form = SeatBookingForm(user=request.user, initial=initial)
    
    context = {
        'form': form,
        'max_booking_hours': 4,
    }
    return render(request, 'library/booking.html', context)


# Keep all other functions (check_in, check_out, cancel_booking, etc.) as they were
# Just making sure the queries are consistent

@login_required
def check_in(request, booking_id):
    """Check into a booked seat"""
    booking = get_object_or_404(SeatBooking, booking_id=booking_id, student=request.user)
    
    if booking.status != 'BOOKED':
        messages.error(request, 'Cannot check in. Booking status is invalid.')
        return redirect('library:my_bookings')
    
    now = timezone.now()
    booking_date_today = booking.date == date.today()
    
    if not booking_date_today:
        messages.error(request, 'You can only check in on the booking date.')
        return redirect('library:my_bookings')
    
    booking_datetime = datetime.combine(booking.date, booking.start_time)
    booking_datetime = timezone.make_aware(booking_datetime)
    
    early_limit = booking_datetime - timedelta(minutes=15)
    late_limit = booking_datetime + timedelta(minutes=30)
    
    if now < early_limit:
        minutes_left = int((early_limit - now).total_seconds() / 60)
        messages.warning(request, f'Too early to check in. Please wait {minutes_left} more minutes.')
    elif now > late_limit:
        booking.status = 'NO_SHOW'
        booking.save()
        messages.error(request, 'Booking marked as no-show. You did not check in on time.')
    else:
        booking.status = 'CHECKED_IN'
        booking.actual_check_in = now
        booking.save()
        
        LibraryLog.objects.create(
            student=request.user,
            seat_number=booking.seat.seat_number,
            action='CHECK_IN',
            details=json.dumps({
                'booking_id': str(booking.booking_id),
                'time': now.strftime('%H:%M:%S')
            })
        )
        
        messages.success(request, f'Checked into Seat {booking.seat.seat_number}!')
    
    return redirect('library:my_bookings')


@login_required
def check_out(request, booking_id):
    """Check out from seat"""
    booking = get_object_or_404(SeatBooking, booking_id=booking_id, student=request.user)
    
    if booking.status != 'CHECKED_IN':
        messages.error(request, 'Cannot check out. Not checked in.')
        return redirect('library:my_bookings')
    
    now = timezone.now()
    booking.status = 'CHECKED_OUT'
    booking.actual_check_out = now
    booking.save()
    
    duration = booking.duration_hours or 0
    LibraryLog.objects.create(
        student=request.user,
        seat_number=booking.seat.seat_number,
        action='CHECK_OUT',
        details=json.dumps({
            'booking_id': str(booking.booking_id),
            'duration': duration,
            'time': now.strftime('%H:%M:%S')
        })
    )
    
    messages.success(request, f'Checked out from Seat {booking.seat.seat_number}. Duration: {duration} hours.')
    return redirect('library:my_bookings')


@login_required
def cancel_booking(request, booking_id):
    """Cancel a booking"""
    booking = get_object_or_404(SeatBooking, booking_id=booking_id, student=request.user)
    
    if booking.status not in ['BOOKED']:
        messages.error(request, 'Cannot cancel this booking.')
        return redirect('library:my_bookings')
    is_admin = request.user.is_admin_user()
    
    booking_datetime = datetime.combine(booking.date, booking.start_time)
    booking_datetime = timezone.make_aware(booking_datetime)

    if not is_admin:
      if timezone.now() > booking_datetime - timedelta(hours=1):
         messages.error(request, 'Cannot cancel booking less than 1 hour before start time.')
         return redirect('library:my_bookings')
    
    
    booking.status = 'CANCELLED'
    booking.save()
    
    LibraryLog.objects.create(
        student=request.user,
        seat_number=booking.seat.seat_number,
        action='CANCEL',
        details=json.dumps({
            'booking_id': str(booking.booking_id),
            'reason': 'User cancelled'
        })
    )
    
    messages.success(request, 'Booking cancelled successfully.')
    return redirect('library:my_bookings')


@login_required
def seat_map(request):
    """Interactive seat map view"""
    today = date.today()
    
    seat_groups = {
        'SILENT': LibrarySeat.objects.filter(seat_type='SILENT', is_available=True).order_by('seat_number'),
        'GROUP': LibrarySeat.objects.filter(seat_type='GROUP', is_available=True).order_by('seat_number'),
        'COMPUTER': LibrarySeat.objects.filter(seat_type='COMPUTER', is_available=True).order_by('seat_number'),
        'GENERAL': LibrarySeat.objects.filter(seat_type='GENERAL', is_available=True).order_by('seat_number'),
    }
    
    today_bookings = SeatBooking.objects.filter(
        date=today,
        status__in=['BOOKED', 'CHECKED_IN']
    )
    
    occupied_seat_ids = list(today_bookings.values_list('seat_id', flat=True))
    
    context = {
        'seat_groups': seat_groups,
        'today': today,
        'occupied_seat_ids': occupied_seat_ids,
    }
    return render(request, 'library/seat_map.html', context)


@login_required
def library_analytics(request):
    """Admin view for library analytics"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('library:seat_availability')
    
    today = date.today()
    month_ago = today - timedelta(days=30)
    
    total_seats = LibrarySeat.objects.filter(is_available=True).count()
    
    today_booked = SeatBooking.objects.filter(
        date=today,
        status__in=['BOOKED', 'CHECKED_IN']
    ).values_list('seat_id', flat=True).distinct()
    
    available_seats = LibrarySeat.objects.filter(
        is_available=True
    ).exclude(id__in=today_booked).count()
    
    total_bookings = SeatBooking.objects.count()
    
    active_bookings = SeatBooking.objects.filter(
        Q(status='BOOKED', date__gte=today) | Q(status='CHECKED_IN')
    ).count()
    
    today_bookings = SeatBooking.objects.filter(
        date=today,
        status__in=['BOOKED', 'CHECKED_IN']
    ).count()
    
    daily_stats = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_bookings = SeatBooking.objects.filter(date=day).count()
        day_checkins = SeatBooking.objects.filter(
            date=day, 
            status__in=['CHECKED_IN', 'CHECKED_OUT']
        ).count()
        
        daily_stats.append({
            'date': day,
            'total': day_bookings,
            'checked_in': day_checkins
        })
    
    recent_logs = LibraryLog.objects.select_related('student').order_by('-timestamp')[:20]
    
    context = {
        'total_seats': total_seats,
        'available_seats': available_seats,
        'total_bookings': total_bookings,
        'active_bookings': active_bookings,
        'today_bookings': today_bookings,
        'daily_stats': daily_stats,
        'recent_logs': recent_logs,
    }
    
    return render(request, 'library/analytics.html', context)


@staff_member_required
def setup_library_seats(request):
    """Admin-only view to populate library seats"""
    try:
        from .library_seats import populate_library_seats
        total = populate_library_seats()
        messages.success(request, f'Successfully created {total} library seats!')
    except Exception as e:
        messages.error(request, f'Error creating seats: {str(e)}')
    return redirect('library:seat_availability')
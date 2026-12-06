# apps/library/admin.py - SIMPLE VERSION
from django.contrib import admin
from .models import LibrarySeat, SeatBooking, LibraryLog, LibraryHour

@admin.register(LibrarySeat)
class LibrarySeatAdmin(admin.ModelAdmin):
    list_display = ('seat_number', 'seat_type', 'is_available', 'created_at')
    list_filter = ('seat_type', 'is_available')
    search_fields = ('seat_number',)
    list_editable = ('is_available',)

@admin.register(SeatBooking)
class SeatBookingAdmin(admin.ModelAdmin):
    list_display = ('booking_id', 'student', 'seat', 'date', 'status')
    list_filter = ('status', 'date', 'booking_type')
    search_fields = ('student__username', 'seat__seat_number')

@admin.register(LibraryLog)
class LibraryLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'student', 'seat_number', 'action')
    list_filter = ('action', 'timestamp')
    search_fields = ('student__username', 'seat_number')

@admin.register(LibraryHour)
class LibraryHourAdmin(admin.ModelAdmin):
    list_display = ('day_of_week', 'opening_time', 'closing_time', 'is_closed')
    list_filter = ('is_closed',)
    list_editable = ('opening_time', 'closing_time', 'is_closed')
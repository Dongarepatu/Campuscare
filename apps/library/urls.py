# apps/library/urls.py
from django.urls import path
from . import views

app_name = 'library'

urlpatterns = [
    # Dashboard
    path('', views.library_dashboard, name='dashboard'),
    path('setup-seats/', views.setup_library_seats, name='setup_seats'),
    path('profile/', views.profile_view, name='profile'),
    path('logout/', views.logout_view, name='logout'),
    # Seat browsing
    path('availability/', views.seat_availability, name='seat_availability'),
    path('seat-map/', views.seat_map, name='seat_map'),
    
    # Booking
    path('book/', views.book_seat, name='book_seat'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    
    # Booking actions
    path('check-in/<uuid:booking_id>/', views.check_in, name='check_in'),
    path('check-out/<uuid:booking_id>/', views.check_out, name='check_out'),
    path('cancel/<uuid:booking_id>/', views.cancel_booking, name='cancel_booking'),
    
    # Admin analytics
    path('analytics/', views.library_analytics, name='analytics'),
]
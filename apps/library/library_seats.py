# apps/library/library_seats.py
import os
import sys
import django

# Add project root to Python path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, BASE_DIR)

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campuscare.settings')
django.setup()

from apps.library.models import LibrarySeat, LibraryHour
from datetime import time


def populate_library_seats():
    """Populates the library with seats and sets library hours"""
    print('Starting library setup...')
    # Clear existing seats
    LibrarySeat.objects.all().delete()
    print('⚠️  Cleared existing seats')

    # Create Silent Zone seats (S-01 to S-10)
    for i in range(1, 11):
        LibrarySeat.objects.create(
            seat_number=f'S-{i:02d}',
            seat_type='SILENT',
            is_available=True
        )
    print('✓ Created 10 Silent Zone seats')

    # Create Group Study seats (G-01 to G-10)
    for i in range(1, 11):
        LibrarySeat.objects.create(
            seat_number=f'G-{i:02d}',
            seat_type='GROUP',
            is_available=True
        )
    print('✓ Created 10 Group Study seats')

    # Create Computer Station seats (C-01 to C-10)
    for i in range(1, 11):
        LibrarySeat.objects.create(
            seat_number=f'C-{i:02d}',
            seat_type='COMPUTER',
            is_available=True
        )
    print('✓ Created 10 Computer Station seats')

    # Create General seats (GN-01 to GN-10)
    for i in range(1, 11):
        LibrarySeat.objects.create(
            seat_number=f'GN-{i:02d}',
            seat_type='GENERAL',
            is_available=True
        )
    print('✓ Created 10 General seats')

    # Set up library hours
    LibraryHour.objects.all().delete()
    
    days = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    
    for day_num, day_name in days:
        LibraryHour.objects.create(
            day_of_week=day_num,
            opening_time=time(8, 0),  # 8:00 AM
            closing_time=time(22, 0),  # 10:00 PM
            is_closed=False
        )
    
    print('✓ Set library hours: 8:00 AM - 10:00 PM (All days)')

    total_seats = LibrarySeat.objects.count()
    print(f'\n✓ Successfully created {total_seats} library seats!')
    print('✓ Library hours configured for all days!')
    return total_seats


if __name__ == '__main__':
    # This allows running the script directly
    import django
    import os
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campuscare.settings')
    django.setup()
    populate_library_seats()
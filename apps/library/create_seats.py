#!/usr/bin/env python
"""
Script to create library seats
Save this as: apps/library/create_seats.py
Run with: python -m apps.library.create_seats
"""

import os
import sys
import django

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campuscare.settings')
django.setup()

from apps.library.models import LibrarySeat, LibraryHour
from datetime import time


def create_seats():
    """Create all library seats"""
    
    print("=" * 60)
    print("LIBRARY SEAT CREATION SCRIPT")
    print("=" * 60)
    
    # Check existing seats
    existing = LibrarySeat.objects.count()
    print(f"\nExisting seats in database: {existing}")
    
    if existing > 0:
        response = input("\nDo you want to delete existing seats? (yes/no): ")
        if response.lower() == 'yes':
            LibrarySeat.objects.all().delete()
            print("✓ Deleted all existing seats")
    
    print("\nCreating new seats...\n")
    
    # Create Silent Zone seats (S-01 to S-10)
    silent_created = 0
    for i in range(1, 11):
        seat, created = LibrarySeat.objects.get_or_create(
            seat_number=f'S-{i:02d}',
            defaults={
                'seat_type': 'SILENT',
                'is_available': True
            }
        )
        if created:
            silent_created += 1
    print(f"✓ Created {silent_created} Silent Zone seats (S-01 to S-10)")
    
    # Create Group Study seats (G-01 to G-10)
    group_created = 0
    for i in range(1, 11):
        seat, created = LibrarySeat.objects.get_or_create(
            seat_number=f'G-{i:02d}',
            defaults={
                'seat_type': 'GROUP',
                'is_available': True
            }
        )
        if created:
            group_created += 1
    print(f"✓ Created {group_created} Group Study seats (G-01 to G-10)")
    
    # Create Computer Station seats (C-01 to C-10)
    computer_created = 0
    for i in range(1, 11):
        seat, created = LibrarySeat.objects.get_or_create(
            seat_number=f'C-{i:02d}',
            defaults={
                'seat_type': 'COMPUTER',
                'is_available': True
            }
        )
        if created:
            computer_created += 1
    print(f"✓ Created {computer_created} Computer Station seats (C-01 to C-10)")
    
    # Create General seats (GN-01 to GN-10)
    general_created = 0
    for i in range(1, 11):
        seat, created = LibrarySeat.objects.get_or_create(
            seat_number=f'GN-{i:02d}',
            defaults={
                'seat_type': 'GENERAL',
                'is_available': True
            }
        )
        if created:
            general_created += 1
    print(f"✓ Created {general_created} General seats (GN-01 to GN-10)")
    
    # Setup library hours
    print("\nSetting up library hours...")
    
    days = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    
    hours_created = 0
    for day_num, day_name in days:
        hour, created = LibraryHour.objects.get_or_create(
            day_of_week=day_num,
            defaults={
                'opening_time': time(8, 0),  # 8:00 AM
                'closing_time': time(22, 0),  # 10:00 PM
                'is_closed': False
            }
        )
        if created:
            hours_created += 1
    
    print(f"✓ Configured {hours_created} day(s) library hours (8:00 AM - 10:00 PM)")
    
    # Final summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    total_seats = LibrarySeat.objects.count()
    available_seats = LibrarySeat.objects.filter(is_available=True).count()
    
    print(f"\n✓ Total seats in database: {total_seats}")
    print(f"✓ Available seats: {available_seats}")
    
    # Show breakdown by type
    print("\nSeats by type:")
    for seat_type, display_name in LibrarySeat.SEAT_TYPES:
        count = LibrarySeat.objects.filter(seat_type=seat_type).count()
        print(f"  - {display_name}: {count} seats")
    
    print("\n" + "=" * 60)
    print("✓ SETUP COMPLETE!")
    print("=" * 60)
    print("\nYou can now visit: http://127.0.0.1:8000/library/availability/\n")


if __name__ == '__main__':
    try:
        create_seats()
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("\nMake sure you:")
        print("1. Are in the project root directory")
        print("2. Have run 'python manage.py migrate'")
        print("3. Have the correct DJANGO_SETTINGS_MODULE")
        sys.exit(1)
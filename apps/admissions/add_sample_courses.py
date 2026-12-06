"""
Script to add sample courses to the database
Save this as: apps/admissions/add_sample_courses.py
Run with: python apps/admissions/add_sample_courses.py
"""

import os
import sys
import django

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campuscare.settings')
django.setup()

from apps.admissions.models import Course

def add_courses():
    print(" Adding sample courses to database...\n")
    
    # Clear existing courses (optional)
    existing_count = Course.objects.count()
    if existing_count > 0:
        print(f"  Found {existing_count} existing courses.")
        response = input("Do you want to delete them and start fresh? (yes/no): ")
        if response.lower() == 'yes':
            Course.objects.all().delete()
            print("✓ Cleared existing courses\n")
    
    # Sample courses data
    courses_data = [
        {
            "name": "Bachelor of Science[Entire Computer Science]",
            "code": "Bsc[ECS]",
            "duration": "3 Years",
            "seats_available": 120,
            "description": "Comprehensive undergraduate program in Computer Science covering software development, algorithms, data structures, AI, and modern computing technologies.",
            "eligibility": "12th pass (minimum 60% aggregate)",
            "fees": 25000.00,
            "is_active": True
        },
        {
            "name": "Bachelor of Computer Application",
            "code": "BCA",
            "duration": "3 Years",
            "seats_available": 80,
            "description": "Undergraduate program focusing on Computer Application covering software applications, algorithms, data structures, AI, and modern computing technologies.",
            "eligibility": "12th pass  (minimum 60% aggregate)",
            "fees": 25000.00,
            "is_active": True
        },
        
        
        {
            "name": "Bachelor of Commerce",
            "code": "BCOM",
            "duration": "3 Years",
            "seats_available": 150,
            "description": "Undergraduate commerce program covering accounting, taxation, business law, and financial management.",
            "eligibility": "12th pass with Commerce or Mathematics (minimum 50% aggregate)",
            "fees": 45000.00,
            "is_active": True
        },
        {
            "name": "Master of Computer Applications",
            "code": "MCA",
            "duration": "2 Years",
            "seats_available": 50,
            "description": "Postgraduate program in computer applications, software development, database management, and web technologies.",
            "eligibility": "Graduate  (minimum 55% aggregate)",
            "fees": 90000.00,
            "is_active": True
        },
        {
            "name": "Master of Science[ Computer Science]",
            "code": "Msc[CS]",
            "duration": "2 Years",
            "seats_available": 70,
            "description": "Postgraduate program in computer science, software development, database management, and web technologies.",
            "eligibility": "Graduate  (minimum 55% aggregate)",
            "fees": 50000.00,
            "is_active": True
        }
        
        
    
    ]
    
    # Create courses
    created_count = 0
    for course_data in courses_data:
        try:
            course = Course.objects.create(**course_data)
            created_count += 1
            print(f"✓ Created: {course.name}")
        except Exception as e:
            print(f"✗ Error creating {course_data['name']}: {e}")
    
    print(f"\n Successfully created {created_count} courses!")
    print(f"Total courses in database: {Course.objects.count()}")
    
    # Display summary
    print("\n" + "="*60)
    print("COURSES SUMMARY")
    print("="*60)
    for course in Course.objects.all().order_by('name'):
        print(f"• {course.name} ({course.code}) - {course.seats_available} seats")
    print("="*60)

if __name__ == '__main__':
    try:
        add_courses()
    except Exception as e:
        print(f"\n Error: {e}")
        import traceback
        traceback.print_exc()
        print("\nMake sure Django is properly configured!")
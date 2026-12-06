def fix_all_admin_roles():
    from apps.user_management.models import CustomUser
    
    print("\n")
    print("FIXING ADMIN ROLES FOR SUPERUSERS")
    print("\n")
    
    superusers = CustomUser.objects.filter(is_superuser=True)
    
    if not superusers.exists():
        print("No superusers found in the system")
        return
    
    fixed_count = 0
    already_correct = 0
    
    for user in superusers:
        print("\nChecking user: " + user.username)
        print("Current role: " + user.role)
        print("Is superuser: " + str(user.is_superuser))
        print("Is staff: " + str(user.is_staff))
        
        if user.role != 'admin':
            user.role = 'admin'
            user.is_staff = True
            user.save()
            fixed_count += 1
            print("FIXED: Role changed to admin")
        else:
            already_correct += 1
            print("OK: Role already correct")
    
    print("\n")
    print("SUMMARY:")
    print("Total superusers: " + str(superusers.count()))
    print("Fixed: " + str(fixed_count))
    print("Already correct: " + str(already_correct))
    print("\n")


def fix_specific_user(username):
    from apps.user_management.models import CustomUser
    
    try:
        user = CustomUser.objects.get(username=username)
        
        print("\nUser: " + user.username)
        print("Current role: " + user.role)
        print("Is superuser: " + str(user.is_superuser))
        
        if user.is_superuser:
            user.role = 'admin'
            user.is_staff = True
            user.save()
            print("Role updated to admin")
            print("Display name: " + user.get_role_display_name())
        else:
            print("User is not a superuser")
            
    except CustomUser.DoesNotExist:
        print("User not found: " + username)


if __name__ == "__main__":
    fix_all_admin_roles()
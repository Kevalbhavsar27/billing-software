def get_user_branch(user):
    if user.is_superuser:
        return None

    if hasattr(user, 'userprofile'):
        return user.userprofile.branch

    return None


def get_user_role(user):
    if user.is_superuser:
        return 'Super Admin'

    if hasattr(user, 'userprofile'):
        return user.userprofile.role

    return 'Staff'
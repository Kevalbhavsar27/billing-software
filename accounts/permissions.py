from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def role_required(allowed_roles=[]):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            if not hasattr(request.user, 'userprofile'):
                messages.error(request, "User profile not found.")
                return redirect('dashboard')

            if request.user.userprofile.role in allowed_roles:
                return view_func(request, *args, **kwargs)

            messages.error(request, "You do not have permission.")
            return redirect('dashboard')

        return wrapper
    return decorator
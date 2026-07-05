from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from .models import Profile


def role_for(user):
    if user.is_superuser:
        return Profile.ADMIN
    profile = getattr(user, "profile", None)
    return profile.role if profile else Profile.STUDENT


def role_required(*roles):
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if request.user.is_superuser or role_for(request.user) in roles:
                return view_func(request, *args, **kwargs)
            messages.error(request, "You do not have permission to open that area.")
            return redirect("dashboard")

        return wrapper

    return decorator


def is_teacher_or_admin(user):
    return user.is_superuser or role_for(user) in {Profile.ADMIN, Profile.TEACHER}

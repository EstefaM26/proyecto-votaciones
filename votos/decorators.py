from django.shortcuts import redirect
from functools import wraps

def role_required(allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            rol = request.session.get('rol')
            if rol in allowed_roles:
                return view_func(request, *args, **kwargs)
            return redirect('no_autorizado')  # Manda a una página de "No autorizado"
        return _wrapped_view
    return decorator

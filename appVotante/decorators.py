from django.shortcuts import redirect

def role_required(allowed_roles):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            rol = request.session.get('rol')
            if rol in allowed_roles:
                return view_func(request, *args, **kwargs)
            return redirect('appVotante:login_votante')  # Si no tiene permisos, va a login
        return _wrapped_view
    return decorator

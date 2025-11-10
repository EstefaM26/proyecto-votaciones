from django.shortcuts import redirect

def role_required(roles_permitidos):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            # ✅ Permitir acceso si hay votante_id en sesión
            if 'votante_id' in request.session:
                return view_func(request, *args, **kwargs)
            return redirect('appVotante:login_votante')
        return _wrapped_view
    return decorator


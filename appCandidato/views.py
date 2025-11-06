from django.shortcuts import render, redirect
from django.contrib import messages
from votos.views import login
from votos.models import Usuario ,Candidato, Propuesta
from django.core.paginator import Paginator
from django.db.models import Q
from .forms import Actualizar_foto, ActualizarPropuesta
from django.http import JsonResponse
from .decorators import role_required
from django.utils.timezone import now
from datetime import datetime, timedelta
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages


from django.http import HttpResponse

def prueba_autenticacion(request):
    if request.user.is_authenticated:
        return HttpResponse(f"Estás autenticado como {request.user.username}")
    else:
        return HttpResponse("NO estás autenticado")


# Create your views here.

@role_required(['candidato'])
def candidato(request):
    if not request.session.get('is_authenticated'):
        return redirect('login')
    
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, "Debes iniciar sesión.")
        return redirect('login')

    try:
        usuario = Usuario.objects.get(idUsuario=user_id)
    except Usuario.DoesNotExist:
        # ⚠️ El usuario guardado en sesión ya no existe
        messages.error(request, "Tu cuenta ya no existe o fue eliminada. Por favor inicia sesión nuevamente.")
        # Limpia la sesión para evitar bucles
        request.session.flush()
        return redirect('login')

    
    user_id = request.session.get('user_id')
    usuario = Usuario.objects.get(idUsuario=user_id)
    nombre_usuario = request.session.get('NombreUsuario')
    query = request.GET.get('q', '')

    candidato_actual = None
    try:
        # Nota: Asume que hay una relación de uno a uno o que solo puede haber un Candidato por Usuario
        candidato_actual = Candidato.objects.get(usuario=usuario) 
    except Candidato.DoesNotExist:
        # Esto podría ocurrir si el usuario tiene rol 'candidato' pero aún no se ha creado el registro
        print(f"⚠️ El usuario {usuario.username} no tiene un registro de Candidato.")
    
    candidatos = Candidato.objects.select_related('usuario').prefetch_related('propuesta_set')
    if query:
        candidatos = candidatos.filter(
            Q(usuario__nombres_usuario__icontains=query) |
            Q(usuario__apellidos_usuario__icontains=query)
        )

    paginator = Paginator(candidatos, 5)  # 5 candidatos 
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'user_id': user_id,
        'nombre_usuario': nombre_usuario,
        'usuario': usuario,
        'candidato_actual': candidato_actual,
        'page_obj': page_obj,
        'query': query,
    }
    print(query)
    return render(request, 'appCandidato/panel_candidato.html',context)


def registro_informacion(request):
    if not request.session.get('is_authenticated'):
        return redirect('login')  # asegúrate que 'login' sea el nombre correcto de tu vista/login

    user_id = request.session.get('user_id')
    usuario = Usuario.objects.get(idUsuario=user_id)
    nombre_usuario = request.session.get('NombreUsuario')

    fin_postulacion = datetime.now() + timedelta(days=30)  # fecha 30 días después

    # Verifica si usuario tiene rol candidato
    if usuario.rol_id != 2:
        return JsonResponse({
            "success": False,
            "mensaje": "El usuario no tiene rol de candidato."
        })

    # Intenta obtener el candidato o crear si no existe
    try:
        candidato = Candidato.objects.get(usuario=usuario)
    except Candidato.DoesNotExist:
        candidato = Candidato.objects.create(
            usuario=usuario,
            fin_postulacion=fin_postulacion
        )
        print("🟢 Candidato creado automáticamente:", candidato.idCandidato)  # o cualquier campo que quieras mostrar

    if request.method == 'POST':
        form_type = request.POST.get('form_type')
        if not form_type:
            return JsonResponse({"success": False, "mensaje": "No form type provided"})

        if form_type == 'form_foto':
            print("Formulario de foto recibido")
            form_foto = Actualizar_foto(request.POST, request.FILES, instance=candidato)
            if form_foto.is_valid():
                form_foto.save()
                return JsonResponse({"success": True, "mensaje": "Foto actualizada correctamente"})
            else:
                return JsonResponse({"success": False, "mensaje": form_foto.errors})

        elif form_type == 'form_propuesta':
            print("Formulario de propuesta recibido")
            form_propuesta = ActualizarPropuesta(request.POST, request.FILES)
            if form_propuesta.is_valid():
                propuesta = form_propuesta.save(commit=False)
                propuesta.candidato = candidato
                propuesta.save()
                print("Propuesta guardada:", propuesta.titulo)
                return JsonResponse({"success": True, "mensaje": "Propuesta registrada correctamente."})
            else:
                print("Errores:", form_propuesta.errors)
                return JsonResponse({"success": False, "mensaje": form_propuesta.errors})

    context = {
        'user_id': user_id,
        'nombre_usuario': nombre_usuario,
        'usuario': usuario,
        'form_foto': Actualizar_foto(instance=candidato),
        'form_propuesta': ActualizarPropuesta(),
    }

    return render(request, 'appCandidato/registro_informacion.html', context)

def no_autorizado(request):
    return render(request, 'no_autorizado.html')


<<<<<<< HEAD
"""def validar_mi_informacion(request):
    
    if not request.user.is_authenticated:
        return JsonResponse({'status': 'no_autenticado'}, status=403)

    try:
        candidato = Candidato.objects.get(usuario=request.user)
    except Candidato.DoesNotExist:
        return JsonResponse({'status': 'no_es_candidato'}, status=404)

    faltantes = []

    if not candidato.foto:
        faltantes.append("foto")

    propuestas = Propuesta.objects.filter(candidato=candidato)
    if not propuestas.exists():
        faltantes.append("propuesta")
    else:
        for propuesta in propuestas:
            if not propuesta.titulo or not propuesta.descripcion:
                faltantes.append("propuesta_incompleta")
                break

    if faltantes:
        return JsonResponse({
            'status': 'incompleto',
            'mensaje': 'Tu información está incompleta.',
            'candidatos': [{
                'id': candidato.idCandidato,
                'nombre': f"{candidato.usuario.nombres_usuario} {candidato.usuario.apellidos_usuario}",
                'faltantes': list(set(faltantes)),
            }]
        })

    return JsonResponse({
        'status': 'completo',
        'mensaje': 'Tu información está completa.'
    })
"""

def validar_mi_informacion(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({'status': 'no_autenticado'}, status=403)

    try:
        usuario = Usuario.objects.get(idUsuario=user_id)
    except Usuario.DoesNotExist:
        return JsonResponse({'status': 'no_encontrado'}, status=404)

    # Verifica si el usuario tiene rol de candidato (ajusta el ID según tu DB)
    if usuario.rol.nombre.lower() != 'candidato':
        return JsonResponse({'status': 'no_es_candidato'}, status=403)

    # Intenta obtener el candidato, o créalo si no existe
    candidato, creado = Candidato.objects.get_or_create(
        usuario=usuario,
        defaults={
            # Puedes asignar una fecha de fin provisional (por ejemplo, 7 días después)
            'fin_postulacion': now() + timedelta(days=7),
        }
    )

    faltantes = []

    # Verifica si falta la foto
    if not candidato.foto:
        faltantes.append("foto")

    # Verifica si tiene al menos una propuesta completa
    propuestas = Propuesta.objects.filter(candidato=candidato)
    if not propuestas.exists():
        faltantes.append("propuesta")
    else:
        for propuesta in propuestas:
            if not propuesta.titulo or not propuesta.descripcion:
                faltantes.append("propuesta_incompleta")
                break

    if faltantes:
        return JsonResponse({
            'status': 'incompleto',
            'mensaje': 'Tu información está incompleta.',
            'candidatos': [{
                'id': candidato.idCandidato,
                'nombre': f"{usuario.nombres_usuario} {usuario.apellidos_usuario}",
                'faltantes': list(set(faltantes)),
            }]
        })

    return JsonResponse({
        'status': 'completo',
        'mensaje': 'Tu información está completa.'
    })
=======
@role_required(['candidato'])
def mis_propuestas(request):
    """Vista para listar todas las propuestas del candidato"""
    if not request.session.get('is_authenticated'):
        return redirect(login)
    
    user_id = request.session.get('user_id')
    usuario = Usuario.objects.get(idUsuario=user_id)
    nombre_usuario = request.session.get('NombreUsuario')
    
    try:
        candidato = Candidato.objects.get(usuario=usuario)
        propuestas = Propuesta.objects.filter(candidato=candidato).order_by('-id')
    except Candidato.DoesNotExist:
        messages.error(request, 'No tienes un perfil de candidato registrado.')
        return redirect('appCandidato:registro_informacion')
    
    context = {
        'user_id': user_id,
        'nombre_usuario': nombre_usuario,
        'usuario': usuario,
        'candidato': candidato,
        'propuestas': propuestas,
    }
    
    return render(request, 'appCandidato/mis_propuestas.html', context)


@role_required(['candidato'])
def crear_propuesta(request):
    """Vista para crear una nueva propuesta"""
    if not request.session.get('is_authenticated'):
        return redirect(login)
    
    user_id = request.session.get('user_id')
    usuario = Usuario.objects.get(idUsuario=user_id)
    
    try:
        candidato = Candidato.objects.get(usuario=usuario)
    except Candidato.DoesNotExist:
        messages.error(request, 'No tienes un perfil de candidato registrado.')
        return redirect('appCandidato:registro_informacion')
    
    if request.method == 'POST':
        form = ActualizarPropuesta(request.POST, request.FILES)
        if form.is_valid():
            propuesta = form.save(commit=False)
            propuesta.candidato = candidato
            propuesta.save()
            messages.success(request, '✅ Propuesta creada exitosamente.')
            return redirect('appCandidato:mis_propuestas')
        else:
            messages.error(request, 'Error al crear la propuesta. Verifica los campos.')
    else:
        form = ActualizarPropuesta()
    
    context = {
        'usuario': usuario,
        'nombre_usuario': request.session.get('NombreUsuario'),
        'form': form,
        'accion': 'Crear',
    }
    
    return render(request, 'appCandidato/form_propuesta.html', context)


@role_required(['candidato'])
def editar_propuesta(request, id_propuesta):
    """Vista para editar una propuesta existente"""
    if not request.session.get('is_authenticated'):
        return redirect(login)
    
    user_id = request.session.get('user_id')
    usuario = Usuario.objects.get(idUsuario=user_id)
    
    try:
        candidato = Candidato.objects.get(usuario=usuario)
        propuesta = Propuesta.objects.get(id=id_propuesta, candidato=candidato)
    except (Candidato.DoesNotExist, Propuesta.DoesNotExist):
        messages.error(request, 'Propuesta no encontrada.')
        return redirect('appCandidato:mis_propuestas')
    
    if request.method == 'POST':
        form = ActualizarPropuesta(request.POST, request.FILES, instance=propuesta)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Propuesta actualizada exitosamente.')
            return redirect('appCandidato:mis_propuestas')
        else:
            messages.error(request, 'Error al actualizar la propuesta.')
    else:
        form = ActualizarPropuesta(instance=propuesta)
    
    context = {
        'usuario': usuario,
        'nombre_usuario': request.session.get('NombreUsuario'),
        'form': form,
        'propuesta': propuesta,
        'accion': 'Editar',
    }
    
    return render(request, 'appCandidato/form_propuesta.html', context)


@role_required(['candidato'])
def eliminar_propuesta(request, id_propuesta):
    """Vista para eliminar una propuesta"""
    if not request.session.get('is_authenticated'):
        return redirect(login)
    
    user_id = request.session.get('user_id')
    usuario = Usuario.objects.get(idUsuario=user_id)
    
    try:
        candidato = Candidato.objects.get(usuario=usuario)
        propuesta = Propuesta.objects.get(id=id_propuesta, candidato=candidato)
        propuesta.delete()
        messages.success(request, '✅ Propuesta eliminada exitosamente.')
    except (Candidato.DoesNotExist, Propuesta.DoesNotExist):
        messages.error(request, 'Propuesta no encontrada.')
    
    return redirect('appCandidato:mis_propuestas')
>>>>>>> origin/CRUD_propuestas

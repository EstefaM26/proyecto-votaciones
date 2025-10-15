from django.shortcuts import render, redirect
from django.contrib import messages
from votos.views import login
from votos.models import Usuario ,Candidato, Propuesta
from django.core.paginator import Paginator
from django.db.models import Q
from .forms import Actualizar_foto, ActualizarPropuesta
from django.http import JsonResponse
from .decorators import role_required

from datetime import datetime, timedelta





# Create your views here.

@role_required(['candidato'])
def candidato(request):
    if not request.session.get('is_authenticated'):
        return redirect(login)
    
    user_id = request.session.get('user_id')
    usuario = Usuario.objects.get(idUsuario=user_id)
    nombre_usuario = request.session.get('NombreUsuario')
    query = request.GET.get('q', '')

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

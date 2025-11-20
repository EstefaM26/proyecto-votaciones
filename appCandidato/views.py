from django.shortcuts import render, redirect
from django.contrib import messages


from django.core.paginator import Paginator

from .forms import Actualizar_foto, ActualizarPropuesta
from django.http import JsonResponse, HttpResponse
from .decorators import role_required
from django.utils.timezone import now
from datetime import datetime, timedelta
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages



from django.contrib.auth.decorators import login_required
from django.utils import timezone

from votos.models import Usuario, Roles, Cualidad, Candidato, Propuesta, Postulacion
from django.db.models import Q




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

    
    print("Usuario:", request.session['user_id'])
    print("Autenticado:", request.user.is_authenticated)

    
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



def actualizar_perfil(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    usuario = Usuario.objects.get(idUsuario=user_id)
    candidato, created = Candidato.objects.get_or_create(usuario=usuario)

    if request.method == 'POST':
        foto = request.FILES.get('foto')
        vacante = request.POST.get('vacante')
        cualidades = request.POST.get('cualidades')

        if foto:
            candidato.foto = foto
        if vacante:
            candidato.vacante = vacante
        if cualidades:
            candidato.cualidades = cualidades

        candidato.save()
        return redirect('appCandidato:candidato')  # Redirige al panel

    context = {
        'usuario': usuario,
        'candidato': candidato,
    }
    return render(request, 'appCandidato/actualizar_perfil.html', context)


# appCandidato/views.py
from django.shortcuts import render, redirect


import random

emojis = ['😃','💪','🔥','🌟']  # ejemplo

# appCandidato/views.py
from django.shortcuts import render, get_object_or_404


def detalles_candidato(request, idCandidato):
    # Obtener el candidato o devolver 404 si no existe
    candidato = get_object_or_404(Candidato, idCandidato=idCandidato)

    
    # Obtener las 4 últimas cualidades del candidato
    cualidades = candidato.cualidades.order_by('-idCualidad')[:4]

    # Obtener las 4 últimas propuestas del candidato
    # Suponiendo que haya un campo ManyToMany o ForeignKey llamado 'propuestas'
    # Si es un ForeignKey en otra tabla, se podría hacer algo como candidato.propuesta_set.all()
    if hasattr(candidato, 'propuestas'):
        propuestas = candidato.propuestas.order_by('-id')[:4]
    else:
        propuestas = []

    # Foto y video (asumiendo que son campos ImageField y FileField)
    foto = candidato.foto if hasattr(candidato, 'foto') else None
    video = candidato.video if hasattr(candidato, 'video') else None

    # Pasar todos los datos al template
    context = {
        'candidato': candidato,
        'cualidades': cualidades,
        'propuestas': propuestas,
        'foto': foto,
        'video': video,
    }

    return render(request, 'detalle_candidato.html',  {'candiadto': candidato}, context)









def volver_candidato(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "msg": "Método no permitido"})

    try:
        id_usuario = request.POST.get("idUsuario")
        propuesta_txt = request.POST.get("propuesta")
        cualidades_txt = request.POST.get("cualidades")
        foto = request.FILES.get("foto")
        video = request.FILES.get("video")

        usuario = get_object_or_404(Usuario, idUsuario=id_usuario)

        # VALIDACIONES
        if not propuesta_txt or len(propuesta_txt) < 10:
            return JsonResponse({"ok": False, "msg": "La propuesta es muy corta"})

        if not cualidades_txt or len(cualidades_txt) < 10:
            return JsonResponse({"ok": False, "msg": "Las cualidades son muy cortas"})

        if not foto:
            return JsonResponse({"ok": False, "msg": "Debes subir una foto"})

        vacante = Postulacion.objects.first()
        if not vacante:
            return JsonResponse({"ok": False, "msg": "No hay una postulación activa"})

        # -------------------------
        # 🔹 CREAR CANDIDATO
        # -------------------------
        candidato = Candidato.objects.create(
            usuario=usuario,  # ✔ TU MODELO USA "usuario"
            foto=foto,
            vacante=vacante,
            fin_postulacion=timezone.now() + timezone.timedelta(days=3)
        )

        # -------------------------
        # 🔹 CREAR PROPUESTA
        # -------------------------
        Propuesta.objects.create(
            candidato=candidato,
            titulo="Propuesta Principal",
            descripcion=propuesta_txt,
            video=video
        )

        # -------------------------
        # 🔹 AGREGAR CUALIDADES M2M
        # -------------------------
        cualidades_lista = [c.strip() for c in cualidades_txt.split(",")]

        for nombre in cualidades_lista:
            cualidad, created = Cualidad.objects.get_or_create(nombre_cualidad=nombre)
            candidato.cualidades.add(cualidad)

        # -------------------------
        # 🔹 CAMBIAR ROL DEL USUARIO
        # -------------------------
        rol_candidato = Roles.objects.get(nombre="candidato")
        usuario.rol = rol_candidato
        usuario.save()

        return JsonResponse({"ok": True, "msg": "Candidato registrado exitosamente"})

    except Exception as e:
        print("ERROR BACKEND:", e)
        return JsonResponse({"ok": False, "msg": "Error en el servidor"})





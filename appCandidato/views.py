from django.shortcuts import render, redirect
from django.contrib import messages


from django.core.paginator import Paginator


from django.http import JsonResponse, HttpResponse
from .decorators import role_required
from django.utils.timezone import now
from datetime import datetime, timedelta
from django.contrib import messages
from django.shortcuts import  get_object_or_404



from django.contrib.auth.decorators import login_required
from django.utils import timezone

from votos.models import Usuario, Roles, Candidato, Postulacion
from django.db.models import Q
from votos.models import  Candidato,  Usuario, Postulacion, Roles




"""
def prueba_autenticacion(request):
    if request.user.is_authenticated:
        return HttpResponse(f"Estás autenticado como {request.user.username}")
    else:
        return HttpResponse("NO estás autenticado")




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






import random

emojis = ['😃','💪','🔥','🌟']  # ejemplo





 """

def detalles_candidato(request, idCandidato):
    # (Asumiendo que ya corrigiste la URL para que acepte idCandidato)
    candidato = get_object_or_404(Candidato, idCandidato=idCandidato)

    # --- CORRECCIÓN PARA CUALIDADES ---
    lista_cualidades = candidato.cualidades
    try:
        # Ordenar la lista de cualidades por 'idCualidad' descendente y tomar las primeras 4
        cualidades_ordenadas = sorted(
            lista_cualidades, 
            key=lambda c: c['idCualidad'], 
            reverse=True
        )
        cualidades = cualidades_ordenadas[:4]
    except (TypeError, KeyError):
        # En caso de error (lista mal formada o campo vacío), se usa la lista sin ordenar
        cualidades = lista_cualidades[:4] 

    # --- CORRECCIÓN PARA PROPUESTAS ---
    lista_propuestas = candidato.propuestas
    try:
        # Ordenar la lista de propuestas por 'id' descendente y tomar las primeras 4
        propuestas_ordenadas = sorted(
            lista_propuestas, 
            key=lambda p: p['id'], 
            reverse=True
        )
        propuestas = propuestas_ordenadas[:4]
    except (TypeError, KeyError):
        # En caso de error, se usa la lista sin ordenar
        propuestas = lista_propuestas[:4]
    

    # Foto y video
    foto = candidato.foto if hasattr(candidato, 'foto') else None
    video = candidato.video if hasattr(candidato, 'video') else None

    context = {
        'candidato': candidato,
        'cualidades': cualidades,
        'propuestas': propuestas,
        'foto': foto,
        'video': video,
    }

    return render(request, 'detalle_candidato.html', context)








def volver_candidato(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "msg": "Método no permitido"})

    try:
        # 1. RECUPERACIÓN DE DATOS CLAVE Y ARCHIVOS
        id_usuario = request.POST.get("idUsuario")
        foto = request.FILES.get("foto")
        video = request.FILES.get("video")
        
        # -----------------------------------------------
        # 2. PROCESAR DATOS DINÁMICOS Y FILTRAR
        # -----------------------------------------------
        
        propuestas_validas_json = [] 
        cualidades_validas_list = []
        
        # Iterar sobre todos los campos POST para encontrar las propuestas/cualidades dinámicas
        for key, value in request.POST.items():
            value = value.strip()
            
            # --- PROCESAR PROPUESTAS
            if key.startswith("propuesta_txt_") and value:
                if len(value) >= 10:
                    # Guardamos la data con formato JSON, usando el tamaño actual como orden
                    propuestas_validas_json.append({
                        "titulo": f"Propuesta {len(propuestas_validas_json) + 1}",
                        "descripcion": value,
                    })
                # Si no es válida, no se incluye en la lista
            
            # --- PROCESAR CUALIDADES
            elif key.startswith("cualidad_txt_") and value:
                if len(value) >= 5:
                    # Guardamos solo la descripción si es válida
                    cualidades_validas_list.append(value)
                # Si no es válida, no se incluye en la lista


        # -------------------------
        # 3. VALIDACIONES
        # -------------------------
        
        # Validar Mínimo de Propuestas (3)
        if len(propuestas_validas_json) < 3:
             return JsonResponse({"ok": False, "msg": "Debes enviar y describir mínimo 3 propuestas válidas (10 caracteres c/u)."})

        # Validar Mínimo de Cualidades (3)
        if len(cualidades_validas_list) < 3:
            return JsonResponse({"ok": False, "msg": "Debes enviar mínimo 3 cualidades válidas (5 caracteres c/u)."})

        # Validar Foto
        if not foto:
            return JsonResponse({"ok": False, "msg": "Debes subir una foto"})

        # Validar Vacante
        vacante = Postulacion.objects.first()
        if not vacante:
            return JsonResponse({"ok": False, "msg": "No hay una postulación activa"})
            
        # Obtener Usuario
        usuario = get_object_or_404(Usuario, idUsuario=id_usuario)

        # -------------------------
        # 4. CREAR Y GUARDAR CANDIDATO
        # -------------------------
        candidato = Candidato.objects.create(
            usuario=usuario,  
            foto=foto,
            video=video, # Se usa el objeto de request.FILES
            vacante=vacante,
            fin_postulacion=timezone.now() + timezone.timedelta(days=3)
        )
        
        # Almacenar los datos dinámicos en los campos JSONField
        candidato.propuestas = propuestas_validas_json
        candidato.cualidades = cualidades_validas_list
        
        candidato.save() 
        
        # -------------------------
        # 5. CAMBIAR ROL DEL USUARIO
        # -------------------------
        # Nota: Asegúrate de que el objeto Roles sea accesible o esté importado correctamente
        rol_candidato = Roles.objects.get(nombre="candidato")
        usuario.rol = rol_candidato
        usuario.save()

        return JsonResponse({"ok": True, "msg": "Candidato registrado exitosamente"})

    except Roles.DoesNotExist:
        return JsonResponse({"ok": False, "msg": "Error: El rol 'candidato' no existe."}, status=500)
    except Exception as e:
        print("ERROR BACKEND:", e)
        return JsonResponse({"ok": False, "msg": f"Error en el servidor: {e}"}, status=500)





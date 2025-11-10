from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import LoginForm , LoginVotanteForm
from .utils import validar_contrasena
from .models import Usuario, Password, FechaVotacion, Candidato, Propuesta, Voto
import hashlib, random
from datetime import datetime
from django.utils import timezone
from votos.models import Usuario, Candidato, Propuesta
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.decorators.cache import never_cache
from django.http import JsonResponse

def index(request):
    print('servi carechimba')
    user_id = request.session.get('user_id')
    nombre_usuario = request.session.get('NombreUsuario')

    if user_id is None:
        print('No hay Sesiones')
    else:
        print(user_id, nombre_usuario)
    
    ultima_fecha = FechaVotacion.objects.order_by('-id').first()
    tiempo_restante = None
    fecha_fin_js = None 

    if ultima_fecha and ultima_fecha.fecha_fin:
        ahora = timezone.now()
        diferencia = ultima_fecha.fecha_fin - ahora

        if diferencia.total_seconds() > 0:
            fecha_fin_js = ultima_fecha.fecha_fin.isoformat()  
            tiempo_restante = f'{diferencia.days} días'
        else:
            tiempo_restante = "La votación ya finalizó."

    context = {
        'ultima_fecha': ultima_fecha,
        'tiempo_restante': tiempo_restante,
        'fecha_fin_js': fecha_fin_js,
        'usuario_logueado': user_id is not None,
        'nombre_usuario': nombre_usuario
    }
    return render(request, 'index.html', context)

@never_cache
def login(request):
    if request.session.get('user_id'):
        rol = request.session.get('rol') # Asegúrate de que el rol se guarda correctamente en el login exitoso

        if rol == 'gestor':
            return redirect('appGestor:gestor')
        elif rol == 'candidato':
            return redirect('appCandidato:candidato')
        elif rol == 'votante':
            return redirect('appVotante:panel_votante')
        else:
            # Si el rol no se encuentra o es desconocido, puedes redirigir a la página principal o a cerrar sesión.
            messages.warning(request, 'Su sesión está activa, pero el rol es desconocido.')
            return redirect('inicio')
    
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            documento = form.cleaned_data['documento']
            contrasena = form.cleaned_data['contrasena']

            if not documento or not contrasena:
                messages.error(request, 'Los campos no pueden estar vacíos')
                return render(request, "login.html", {'form': form})

            if not validar_contrasena(contrasena):
                messages.error(request, 'La contraseña no cumple con los requisitos')
                return render(request, "login.html", {'form': form})

            try:
                usuario = Usuario.objects.get(numero_documento=documento)
                password = Password.objects.filter(Usuario_id=usuario).latest('fecha_creacion')
                md5 = hashlib.md5(contrasena.encode()).hexdigest()

                if password.password != md5:
                    messages.error(request, 'Contraseña incorrecta')
                    return render(request, "login.html", {'form': form})

                if usuario.Estado.estado and usuario.Estado.estado.lower() == 'inactivo':
                    messages.error(request, 'Usuario inactivo')
                    return render(request, "login.html", {'form': form})

                # Guardamos datos en sesión
                request.session['user_id'] = usuario.idUsuario
                request.session['NombreUsuario'] = usuario.nombres_usuario
                request.session['is_authenticated'] = True

                # AQUÍ definimos el rol correctamente
                rol = usuario.rol.nombre.lower() if usuario.rol.nombre else None
                request.session['rol'] = rol  # Guardamos en sesión

                # Redirección según rol
                if rol == 'gestor':
                    return redirect('appGestor:gestor')
                elif rol == 'candidato':
                    return redirect('appCandidato:candidato')
                elif rol == 'votante':
                    return redirect('appVotante:panel_votante')
                
                else:
                    messages.error(request, 'Permisos insuficientes')
                    return render(request, "login.html", {'form': form})

            except Usuario.DoesNotExist:
                messages.error(request, 'Usuario no encontrado')
                return render(request, "login.html", {'form': form})
            except Password.DoesNotExist:
                messages.error(request, 'Contraseña no encontrada')
                return render(request, "login.html", {'form': form})
    else:
        form = LoginForm()

    return render(request, 'login.html', {'form': form})



def login_votante(request):
    if request.method == 'POST':
        form = LoginVotanteForm(request.POST)
        if form.is_valid():
            tipo_doc = form.cleaned_data['tipo_documento']
            numero_doc = form.cleaned_data['numero_documento']

            # Verificar si el usuario existe
            try:
                usuario = Usuario.objects.get(idTipoDocumento__sigla=tipo_doc, numero_documento=numero_doc)
            except Usuario.DoesNotExist:
                return JsonResponse({'status': 'no_encontrado'})

            # Verificar si ya votó
            if Voto.objects.filter(votante=usuario).exists():
                return JsonResponse({'status': 'ya_voto'})

            # Si no ha votado, guardamos el usuario en sesión para enviar correo
            request.session['votante_id'] = usuario.idUsuario
            return JsonResponse({'status': 'ingresar_correo', 'nombre': usuario.nombres_usuario})

    else:
        form = LoginVotanteForm()

    return render(request, 'loginV.html', {'form': form})

emojis = ['📚', '🎨', '🌱', '🏃‍♀️', '💡', '🧠', '🎤', '🛠️', '🧪', '📢']
def detalles_candidato(request, idCandidato):
    candidato = Candidato.objects.filter(idCandidato=idCandidato).select_related('usuario').first()
    if not candidato:
        messages.error(request, 'Candidato no encontrado')
        return redirect('index')
    
    
    propuestas = Propuesta.objects.filter(candidato=candidato)

    for propuesta in propuestas:
     propuesta.emoji = random.choice(emojis)

    cualidades = candidato.cualidades.order_by('-idCualidad')[:4]
    for cualidad in cualidades:
        cualidad.emoji = random.choice(emojis)

    context = {
        'candidato': candidato,
        'propuestas': propuestas,
        'cualidades': cualidades
    }
    return render(request, 'detalle_candidato.html', context)

def logout_view(request):
    request.session.flush()  
    return redirect(login)  

def no_autorizado(request):
    return render(request, 'no_autorizado.html')



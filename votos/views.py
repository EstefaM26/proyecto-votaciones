from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .utils import validar_contrasena

import random
from datetime import datetime,timedelta
from django.utils import timezone
from votos.models import Usuario, Candidato, Propuesta, FechaVotacion
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect
from django.contrib import messages

import random




def index(request):
    print('servi carechimba')
    user_id = request.session.get('user_id')
    nombre_usuario = request.session.get('NombreUsuario')
    votante_id = request.session.get('votante_id')
    
    if user_id is None and votante_id is None:
        print('No hay Sesiones')
    elif votante_id is not None:
        print(f"Sesión de votante activa → ID: {votante_id}")
    else:
        print(f"Sesión de usuario {nombre_usuario} con ID {user_id}")

    # Detectar tipo de usuario
    rol = request.session.get('rol')
    tipo_usuario = None
    if votante_id:
        tipo_usuario = 'votante'
    elif rol == 'bienestar':
        tipo_usuario = 'bienestar'
    elif rol == 'admin':
        tipo_usuario = 'admin'

    # Lo demás igual...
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
        'usuario_logueado': user_id or votante_id,
        'nombre_usuario': nombre_usuario,
        'tipo_usuario': tipo_usuario,
    }
    return render(request, 'index.html', context)



emojis = ['📚', '🎨', '🌱', '🏃‍♀️', '💡', '🧠', '🎤', '🛠️', '🧪', '📢']
def detalles_candidato(request, idCandidato):
    candidato = Candidato.objects.filter(idCandidato=idCandidato).select_related('usuario').first()
    if not candidato:
        messages.error(request, 'Candidato no encontrado')
        return redirect('index')
    
    
    propuestas = Propuesta.objects.filter(candidato=candidato)





def no_autorizado(request):
    return render(request, 'no_autorizado.html')

from django.core.paginator import Paginator


def panel_votante(request):
    candidatos = Candidato.objects.select_related('usuario').all()
    paginator = Paginator(candidatos, 8)  # 8 por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj
    }
    return render(request, 'appVotante/panel_votante.html', context)



from django.shortcuts import render

def error_404(request, exception):
    return render(request, 'errors/404.html', status=404)

def error_500(request):
    return render(request, 'errors/500.html', status=500)




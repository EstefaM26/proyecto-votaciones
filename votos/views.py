from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .utils import validar_contrasena
from .models import Usuario, Password, FechaVotacion, Candidato, Propuesta, Voto, TokenVotante
import hashlib, random
from datetime import datetime,timedelta
from django.utils import timezone
from votos.models import Usuario, Candidato, Propuesta
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Candidato, Propuesta
import random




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




emojis = ['🔥', '🌟', '💡', '✅', '🎯']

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





def no_autorizado(request):
    return render(request, 'no_autorizado.html')



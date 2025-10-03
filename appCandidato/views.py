from django.shortcuts import render, redirect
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


def validar_candidatos_completos(request):
    candidatos_incompletos = []

    # Recorremos todos los candidatos
    for candidato in Candidato.objects.all():
        faltantes = []

        # Verificar si tiene foto
        if not candidato.foto:
            faltantes.append("foto")

        # Verificar si tiene al menos una propuesta
        propuestas = Propuesta.objects.filter(candidato=candidato)
        if not propuestas.exists():
            faltantes.append("propuesta")
        else:
            # Verificar que todas las propuestas tengan título y descripción
            for propuesta in propuestas:
                if not propuesta.titulo or not propuesta.descripcion:
                    faltantes.append("propuesta_incompleta")
                    break

        # Si hay elementos faltantes, agregar a la lista
        if faltantes:
            candidatos_incompletos.append({
                'id': candidato.idCandidato,
                'nombre': f"{candidato.usuario.nombres_usuario} {candidato.usuario.apellidos_usuario}",
                'faltantes': list(set(faltantes)),
            })

    if candidatos_incompletos:
        return JsonResponse({
            'status': 'incompleto',
            'mensaje': 'Hay candidatos con información incompleta.',
            'candidatos': candidatos_incompletos
        })

    return JsonResponse({
        'status': 'completo',
        'mensaje': 'Todos los candidatos tienen foto y al menos una propuesta válida.'
    })
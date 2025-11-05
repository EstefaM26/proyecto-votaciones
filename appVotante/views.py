from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from votos.models import Usuario, Candidato
from appVotante.models import Voto
from .decorators import role_required


# Vista principal del votante: lista de candidatos con búsqueda y paginación

@role_required(['votante'])
def votante_view(request):
    query = request.GET.get('q', '')
    
    # Trae solo os candidatos que tiene foto y propuesta
    candidatos = (
        Candidato.objects.select_related('usuario', 'vacante') 
                                   .prefetch_related('cualidades') 
                                   .filter(propuesta__isnull=False) # tiene almenos una propuesta
                                   .filter(foto__isnull=False) # tiene una foto cargada
                                   .exclude(foto__exact='') # la foto no esta vacia
                                   .distinct()
    )    

    print("Candidatos mostrados:", list(candidatos.values_list('idCandidato', flat=True)))                               


    if query:
        candidatos = candidatos.filter(usuario__nombres_usuario__icontains=query)

    # paginacion 
    paginator = Paginator(candidatos, 6)  # 6 candidatos por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # si no hay candidatos, mostrar mensaje de advertencia

    if not page_obj:
        messages.warning(request, "⚠️ No hay candidatos disponibles por el momento." )

    return render(request, 'appVotante/panel_votante.html', {
        'page_obj': page_obj,
        'query': query
    })


def panel_votante(request):
    candidatos = (
        Candidato.objects
        .filter(propuesta__isnull=False)
        .filter(foto__isnull=False)
        .exclude(foto__exact='')
        .distinct()
    )
    return render(request, "panel_votante.html", {"candidatos": candidatos})

# Vista para registrar un voto
def votar(request, idCandidato):
    candidato = get_object_or_404(Candidato, idCandidato=idCandidato)
    votante_id = request.session.get('user_id')  # Debes tener el ID del usuario en sesión

    if not votante_id:
        messages.error(request, "⚠️ Debes iniciar sesión para votar.")
        return redirect('login')  # Ajusta según tu URL de login

    # Evitar que un votante vote más de una vez por el mismo candidato
    if Voto.objects.filter(votante_id=votante_id, candidato=candidato).exists():
        messages.warning(request, "⚠️ Ya votaste por este candidato.")
    else:
        Voto.objects.create(votante_id=votante_id, candidato=candidato)
        messages.success(request, "✅ ¡Voto registrado correctamente!")

    return redirect('appVotante:votante_view')  # Ajusta el nombre de la URL si es diferente


# Vista para mostrar lista completa de candidatos (opcional)
def lista_candidatos(request):
    candidatos = Candidato.objects.select_related('usuario', 'vacante') \
                                   .prefetch_related('cualidades', 'propuesta') \
                                   .all()
    return render(request, 'votante/lista_candidatos.html', {
        'candidatos': candidatos
    })

def no_autorizado(request):
    return render(request, 'no_autorizado.html')


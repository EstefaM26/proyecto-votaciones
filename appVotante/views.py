from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from votos.models import Usuario, Candidato, TokenVotante, Voto
from django.utils import timezone

from votos.models import TokenVotante
from .decorators import role_required
from django.http import JsonResponse
import uuid
from .forms import LoginVotanteForm
from django.core.mail import send_mail
from datetime import timedelta
from django.shortcuts import render, get_object_or_404
from votos.models import Candidato
from uuid import UUID



# Vista principal del votante: lista de candidatos con búsqueda y paginación
def login_votante(request):
    # Si ya inició sesión como votante
    if request.session.get('votante_id'):
        return redirect('appVotante:panel_votante')

    # Si es gestor, redirigir
    if request.session.get('user_id'):
        if request.session.get('rol') == 'gestor':
            return redirect('appGestor:gestor')
        return redirect('inicio')
        
    if request.method == 'POST':
        form = LoginVotanteForm(request.POST)
        if form.is_valid():
            tipo_doc = form.cleaned_data['tipo_documento']
            numero_doc = form.cleaned_data['numero_documento']

            try:
                usuario = Usuario.objects.get(
                    idTipoDocumento__sigla=tipo_doc,
                    numero_documento=numero_doc
                )
            except Usuario.DoesNotExist:
                return JsonResponse({'status': 'no_encontrado'})

            # Verificar si ya votó
            if Voto.objects.filter(votante=usuario).exists():
                return JsonResponse({'status': 'ya_voto'})

            return JsonResponse({
                'status': 'ingresar_correo',
                'nombre': usuario.nombres_usuario,
                'id': usuario.idUsuario
            })

    else:
        form = LoginVotanteForm()

    return render(request, 'AppVotante/loginV.html', {'form': form})

def generar_token(usuario):
    TokenVotante.objects.filter(usuario=usuario).delete()

    nuevo_token = TokenVotante.objects.create(
        usuario=usuario,
        token=str(uuid.uuid4()),
        expiracion=timezone.now() + timedelta(minutes=20)
    )

    return nuevo_token.token

def enviar_token_correo(request):
    if request.method == 'POST':
        correo = request.POST.get('correo')
        votante_id = request.POST.get('votante_id')

        if not votante_id:
            return JsonResponse({'status': 'sesion_perdida'})

        try:
            usuario = Usuario.objects.get(idUsuario=votante_id)
        except Usuario.DoesNotExist:
            return JsonResponse({'status': 'no_encontrado'})

        token = generar_token(usuario)
        link = f"http://127.0.0.1:8000/votante/validar-token/?token={token}"

        send_mail(
            'Tu enlace de votación',
            f'Hola {usuario.nombres_usuario}, haz clic para votar: {link}',
            'no-reply@sistema-electoral.com',
            [correo],
            fail_silently=False,
        )

        return JsonResponse({'status': 'correo_enviado'})

    return JsonResponse({'status': 'error'})



def validar_token(request):
    token_str = request.GET.get('token')

    if not token_str:
        return render(request, 'appVotante/token_invalido.html',
                      {'motivo': 'Falta el token'})

    # Validar formato UUID
    try:
        UUID(token_str)
    except:
        return render(request, 'appVotante/token_invalido.html',
                      {'motivo': 'Token no tiene un formato válido'})

    # Buscar token real
    try:
        token_obj = TokenVotante.objects.get(token=token_str)
    except TokenVotante.DoesNotExist:
        return render(request, 'appVotante/token_invalido.html',
                      {'motivo': 'Token no encontrado'})

    # Expiración
    if token_obj.expiracion < timezone.now():
        token_obj.delete()
        return render(request, 'appVotante/token_invalido.html',
                      {'motivo': 'El token ha expirado'})

    # Ya votó?
    if Voto.objects.filter(votante=token_obj.usuario).exists():
        token_obj.delete()
        return render(request, 'appVotante/token_invalido.html',
                      {'motivo': 'Ya realizaste tu voto'})

    # AHORA sí se crea la sesión
    request.session['votante_id'] = token_obj.usuario.idUsuario

    return redirect('appVotante:panel_votante')

@role_required(['votante'])
def votante_view(request):
    votante_id = request.session.get('votante_id')
    usuario = Usuario.objects.get(idUsuario=votante_id)
    query = request.GET.get('q', '')

    # Trae todos los candidatos y sus relaciones, sin filtrar por foto/propuesta
    candidatos = Candidato.objects.select_related('usuario')\
                                  .prefetch_related('cualidades')\
                                  .all().distinct()

    # Filtro de búsqueda por nombre del usuario
    if query:
        candidatos = candidatos.filter(usuario__nombres_usuario__icontains=query)

    # Paginación: 6 candidatos por página
    paginator = Paginator(candidatos, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Mensaje si no hay candidatos
    if not page_obj.object_list:
        messages.warning(request, "⚠️ No hay candidatos disponibles por el momento.")

    return render(request, 'appVotante/panel_votante.html', {
        'page_obj': page_obj,
        'query': query,
        'nombre_usuario': usuario.nombres_usuario
    })

@role_required(['votante'])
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
        return redirect('appVotante:login_votante')  # Ajusta según tu URL de login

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





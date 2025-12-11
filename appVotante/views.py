from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from votos.models import Usuario, Candidato, TokenVotante, Voto
from django.utils import timezone
from django.conf import settings
from votos.models import TokenVotante
from .decorators import role_required
from django.http import JsonResponse
import uuid
from .forms import LoginVotanteForm
from django.core.mail import send_mail
from datetime import timedelta
from django.shortcuts import render, get_object_or_404
from uuid import UUID
from django.views.decorators.http import require_POST


# Vista principal del votante: lista de candidatos con búsqueda y paginación
def login_votante(request):
    if request.method == 'POST':
        form = LoginVotanteForm(request.POST)
        if form.is_valid():


            tipo_doc = form.cleaned_data['tipo_documento']
            numero_doc = form.cleaned_data['numero_documento']
            fecha_exp = form.cleaned_data['fecha_expedicion']

            try:
                usuario = Usuario.objects.get(
                    idTipoDocumento__sigla=tipo_doc,
                    numero_documento=numero_doc
                )
            except Usuario.DoesNotExist:
                return JsonResponse({'status': 'no_encontrado'})

            # Validar fecha de expedición
            if usuario.fecha_expedicion != fecha_exp:
                return JsonResponse({'status': 'fecha_incorrecta'})

            # Validar si ya votó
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

        print("📨 Correo recibido del formulario:", correo)

        if not votante_id:
            return JsonResponse({'status': 'sesion_perdida'})

        try:
            usuario = Usuario.objects.get(idUsuario=votante_id)
        except Usuario.DoesNotExist:
            return JsonResponse({'status': 'no_encontrado'})

        print("💾 Correo guardado en la BASE DE DATOS:", usuario.email_usuario)

        email_actual = usuario.email_usuario

        # 🚫 Si YA tiene correo y es distinto → NO permitir cambiarlo
        if email_actual not in [None, ""] and email_actual != correo:
            return JsonResponse({'status': 'correo_no_modificable'})

        # 🚫 Verificar si otro usuario ya usa este correo
        if Usuario.objects.filter(email_usuario=correo).exclude(idUsuario=votante_id).exists():
            return JsonResponse({'status': 'correo_ya_usado'})

        # 🟢 Guardar correo solo si estaba vacío o null
        if email_actual in [None, ""]:
            usuario.email_usuario = correo
            usuario.save()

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

    # 1. Obtener la jornada del votante logueado y validar que exista
    jornada_votante = usuario.Jornada

    # 🚨 Validación Crítica 🚨
    if not jornada_votante:
        # Si el votante no tiene jornada, no puede votar.
        messages.error(request, "⚠️ Tu usuario no tiene asignada una Jornada. Contacta al administrador.")
        candidatos = Candidato.objects.none() # Lista vacía
        jornada_nombre = "No Asignada"
    else:
        # Usamos el objeto Jornada para el filtrado seguro
        jornada_nombre = jornada_votante.tipo_jornada
        
        # 2. Aplicar el filtro de jornada al queryset de candidatos
        candidatos = (
            Candidato.objects
            .select_related('usuario', 'usuario__Jornada') 
            .filter(es_blanco=False)
            # 🚨 FILTRO CORREGIDO Y ROBUSTO 🚨
            # Filtramos solo candidatos cuya Jornada coincida con la del votante.
            .filter(usuario__Jornada=jornada_votante) 
            .distinct()
        )

        # Filtro por nombre del usuario asociado al candidato
        if query:
            candidatos = candidatos.filter(
                usuario__nombres_usuario__icontains=query
            )

    # Traer el candidato especial "voto en blanco" (asumimos que es global)
    # Nota: Si el voto en blanco debe ser por Jornada, este filtro también debe cambiar.
    candidato_blanco = Candidato.objects.filter(es_blanco=True).first()
    paginator = Paginator(candidatos, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    if not page_obj.object_list and jornada_votante:
        messages.warning(request, f"⚠️ No hay candidatos disponibles para la jornada {jornada_nombre}.")

    return render(request, 'appVotante/panel_votante.html', {
        'page_obj': page_obj,
        'query': query,
        'nombre_usuario': usuario.nombres_usuario,
        'jornada_nombre': jornada_nombre, 
        'candidato_blanco_id': candidato_blanco.idCandidato if candidato_blanco else None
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


@require_POST
@role_required(['votante'])
def votar(request, idCandidato):
    try:
        candidato = get_object_or_404(Candidato, idCandidato=idCandidato)
        votante_id = request.session.get('votante_id')

        if not votante_id:
            return JsonResponse({'success': False, 'message': 'No has iniciado sesión como votante.'})

        votante = Usuario.objects.get(idUsuario=votante_id)

        # Verificar si ya votó
        if Voto.objects.filter(votante_id=votante_id).exists():
            return JsonResponse({'success': False, 'message': 'Ya realizaste tu voto.'})

        # Registrar voto
        Voto.objects.create(
            votante=votante,
            candidato=candidato
        )

        # Enviar correo
        if votante.email_usuario:
            send_mail(
                subject='Confirmación de voto',
                message=f'Hola {votante.nombres_usuario}, tu voto se registró con éxito.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[votante.email_usuario],
                fail_silently=False,
            )

        # Cerrar sesión
        request.session.flush()

        return JsonResponse({'success': True})

    except Exception as e:
        print("ERROR EN VOTACIÓN:", e)
        return JsonResponse({
            'success': False,
            'message': 'Ocurrió un error al registrar tu voto. Inténtalo nuevamente.'
        })
# Vista para mostrar lista completa de candidatos (opcional)

def no_autorizado(request):
    return render(request, 'no_autorizado.html')





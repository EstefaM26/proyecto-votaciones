# votos/signals.py
import hashlib
import re
from datetime import datetime, timedelta
from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver
from django.utils import timezone

from votos.models import (
    Roles, Estado, TipoDocumento, Programas, Ficha,
    Usuario, Password, Postulacion, Candidato
)

# ✅ 1. Seeder automático (se ejecuta después de migrate)
@receiver(post_migrate)
def insertar_datos_iniciales(sender, **kwargs):
    if sender.name != 'votos':  # Solo ejecutar en esta app
        return

    print("🚀 Insertando datos iniciales (Roles, Estados, Usuarios, etc.)...")

    # Roles
    for r in ['bienestar', 'candidato', 'votante']:
        Roles.objects.get_or_create(nombre=r)

    # Estados
    for e in ['activo', 'inactivo']:
        Estado.objects.get_or_create(estado=e)

    # Tipos de documento
    tipos = [('CC', 'Cédula de Ciudadanía'),
             ('TI', 'Tarjeta de Identidad'),
             ('PP', 'Pasaporte')]
    for sigla, desc in tipos:
        TipoDocumento.objects.get_or_create(sigla=sigla, descripcion=desc)

    # Programas
    programa, _ = Programas.objects.get_or_create(nombre='Programación')
    Ficha.objects.get_or_create(Programa=programa, numeroFicha=123456)

    # Usuario gestor de ejemplo
    rol_bienestar = Roles.objects.get(nombre='bienestar')
    estado_activo = Estado.objects.get(estado='activo')
    tipo_doc_cc = TipoDocumento.objects.get(sigla='CC')
    ficha = Ficha.objects.first()

    usuario, _ = Usuario.objects.get_or_create(
        Estado=estado_activo,
        Ficha=ficha,
        nombres_usuario='Juan',
        apellidos_usuario='Perez',
        idTipoDocumento=tipo_doc_cc,
        numero_documento=12345678,
        email_usuario='juan@example.com',
        numero_celular=3001234567,
        rol=rol_bienestar,
    )

    password = 'Juan1234'
    password_md5 = hashlib.md5(password.encode('utf-8')).hexdigest()
    Password.objects.update_or_create(
        Usuario=usuario,
        defaults={'password': password_md5, 'fecha_vencimiento': datetime.now() + timedelta(days=90)}
    )

    print("✅ Datos iniciales cargados correctamente.\n")


# ✅ 2. Crear automáticamente el candidato “Voto en Blanco”
@receiver(post_save, sender=Postulacion)
def crear_candidato_blanco(sender, instance, created, **kwargs):
    """Cada vez que se crea una Postulación, crear su candidato blanco."""
    if created:
        if not Candidato.objects.filter(vacante=instance, es_blanco=True).exists():
            Candidato.objects.create(
                vacante=instance,
                es_blanco=True,
                fecha_postulacion=timezone.now(),
                fin_postulacion=timezone.now(),
            )
            print(f"🗳️ Candidato 'Voto en Blanco' creado para {instance.nombre_postulacion}")

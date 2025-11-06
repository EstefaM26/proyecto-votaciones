import re
import hashlib
from datetime import datetime, timedelta
from votos.models import Roles, Estado, TipoDocumento, Programas, Ficha, Usuario, Password

def validar_contrasena(password):
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    # Para símbolos, descomenta:
    # if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
    #     return False
    return True

# Inserción roles
roles = ['gestor', 'candidato', 'votante']
for r in roles:
    Roles.objects.get_or_create(nombre=r)

# Inserción estados
estados = ['activo', 'inactivo']
for e in estados:
    Estado.objects.get_or_create(estado=e)

# Tipos documento
tipos_documento = [('CC', 'Cédula de Ciudadanía'), ('TI', 'Tarjeta de Identidad'), ('PP', 'Pasaporte')]
for sigla, desc in tipos_documento:
    TipoDocumento.objects.get_or_create(sigla=sigla, descripcion=desc)

# Programas
programas = ['Programacion', 'Electronica', 'Mecanica']
for p in programas:
    Programas.objects.get_or_create(nombre=p)

# Ficha vinculada al primer programa
programa = Programas.objects.first()
ficha, _ = Ficha.objects.get_or_create(Programa=programa, numeroFicha=123456)

# Obtener referencias
rol_gestor = Roles.objects.get(nombre='gestor')
rol_candidato = Roles.objects.get(nombre='candidato')
rol_votante = Roles.objects.get(nombre='votante')
estado_activo = Estado.objects.get(estado='activo')
tipo_doc_cc = TipoDocumento.objects.get(sigla='CC')

# Usuarios de prueba
usuarios_prueba = [
    {'nombres_usuario': 'Juan', 'apellidos_usuario': 'Perez', 'numero_documento': 12345678, 'email_usuario': 'juan@example.com', 'numero_celular': 3001234567, 'rol': rol_gestor, 'password': 'Juan1234'},
    {'nombres_usuario': 'Maria', 'apellidos_usuario': 'Lopez', 'numero_documento': 87654321, 'email_usuario': 'maria@example.com', 'numero_celular': 3007654321, 'rol': rol_candidato, 'password': 'Maria1234'},
    {'nombres_usuario': 'Carlos', 'apellidos_usuario': 'Gomez', 'numero_documento': 11223344, 'email_usuario': 'carlos@example.com', 'numero_celular': 3001122334, 'rol': rol_votante, 'password': 'Carlos1234'},
]

for u in usuarios_prueba:
    usuario, created = Usuario.objects.get_or_create(
        Estado=estado_activo,
        Ficha=ficha,
        nombres_usuario=u['nombres_usuario'],
        apellidos_usuario=u['apellidos_usuario'],
        idTipoDocumento=tipo_doc_cc,
        numero_documento=u['numero_documento'],
        email_usuario=u['email_usuario'],
        numero_celular=u['numero_celular'],
        rol=u['rol'],
    )
    # Validar contraseña
    if not validar_contrasena(u['password']):
        print(f"La contraseña para {u['email_usuario']} no cumple los requisitos.")
        continue
    # Encriptar con MD5
    password_md5 = hashlib.md5(u['password'].encode('utf-8')).hexdigest()
    # Insertar o actualizar Password
    Password.objects.update_or_create(
        Usuario=usuario,
        defaults={
            'password': password_md5,
            'fecha_vencimiento': datetime.now() + timedelta(days=90),
        }
    )
    print(f"Usuario: {usuario.numero_documento}, Contraseña: {u['password']} (plana), MD5: {password_md5}")

print("Inserción completa.")

# Crear candidato de prueba SIN foto ni propuesta
from votos.models import Candidato, Postulacion

# Obtener usuario con rol candidato (el que creamos nuevo)
usuario_prueba, _ = Usuario.objects.get_or_create(
    Estado=estado_activo,
    Ficha=ficha,
    nombres_usuario='Laura',
    apellidos_usuario='Ruiz',
    idTipoDocumento=tipo_doc_cc,
    numero_documento=44556677,
    email_usuario='laura@example.com',
    numero_celular=3005566778,
    rol=rol_candidato,
)

# Asignar contraseña al usuario Laura
if validar_contrasena('Laura1234'):
    password_md5 = hashlib.md5('Laura1234'.encode('utf-8')).hexdigest()
    Password.objects.update_or_create(
        Usuario=usuario_prueba,
        defaults={
            'password': password_md5,
            'fecha_vencimiento': datetime.now() + timedelta(days=90),
        }
    )
    print("Contraseña asignada a Laura: Laura1234 (plana)")
else:
    print("La contraseña de Laura no cumple con los requisitos.")

# Crear candidato asociado (sin foto ni propuesta)
# Si no tienes vacantes, puedes dejarlo en None o usar una existente
vacante = Postulacion.objects.first()  # Usa una vacante ya existente si hay
Candidato.objects.get_or_create(
    usuario=usuario_prueba,
    defaults={
        'fin_postulacion': datetime.now() + timedelta(days=7),
        'vacante': vacante,
        'foto': None,
    }
)

print("Candidato de prueba (sin foto ni propuesta) creado correctamente.")


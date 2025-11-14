# appGestor/admin.py

from django.contrib import admin

# Importar modelos de votos
from votos.models import (
    Roles,
    Programas,
    Ficha,
    Estado,
    TipoDocumento,
    Usuario,
    Password,
    Propuesta,
    Voto,
    FechaVotacion,
    Postulacion,
    Cualidad
)

# Importar modelos de appCandidato
from appCandidato.models import Candidato

# -------------------------------
# Registro de modelos en el admin
# -------------------------------

# Modelos de votos
admin.site.register(Roles)
admin.site.register(Programas)
admin.site.register(Ficha)
admin.site.register(Estado)
admin.site.register(TipoDocumento)
admin.site.register(Usuario)
admin.site.register(Password)
admin.site.register(Propuesta)
admin.site.register(Voto)
admin.site.register(FechaVotacion)
admin.site.register(Postulacion)
admin.site.register(Cualidad)

# Modelos de appCandidato


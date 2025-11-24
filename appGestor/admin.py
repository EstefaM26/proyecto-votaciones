# appGestor/admin.py

from django.contrib import admin

# Importar modelos de votos
from votos.models import (
    Roles,
    Programas,
    Ficha,
    TipoDocumento,
    Usuario,
    Password,
    
    Voto,
    FechaVotacion,
    Postulacion,
   
)

# Importar modelos de appCandidato


# -------------------------------
# Registro de modelos en el admin
# -------------------------------

# Modelos de votos
admin.site.register(Roles)
admin.site.register(Programas)
admin.site.register(Ficha)
admin.site.register(TipoDocumento)
admin.site.register(Usuario)
admin.site.register(Password)
admin.site.register(Voto)
admin.site.register(FechaVotacion)
admin.site.register(Postulacion)


# Modelos de appCandidato


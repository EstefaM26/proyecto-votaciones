from django.db import models
from votos.models import Usuario

class Vacante(models.Model):
    nombre_postulacion = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre_postulacion


class Candidato(models.Model):
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name="candidatos_usuario"
    )
    nombre_candidato = models.CharField(max_length=100)
    propuesta = models.TextField(blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    vacante = models.ForeignKey(
        Vacante,
        on_delete=models.CASCADE,
        null=True, blank=True, related_name="candidatos"
    )

    def __str__(self):
        return self.nombre_candidato

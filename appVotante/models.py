from django.db import models

# Create your models here.
from django.db import models
from votos.models import Usuario  # Ya existe en tu proyecto


class Voto(models.Model):
    votante = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='votos_votante')
    candidato = models.ForeignKey('appCandidato.Candidato', on_delete=models.CASCADE, related_name='votos_candidato')
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.votante} votó por {self.candidato}"

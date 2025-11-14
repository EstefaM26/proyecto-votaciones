from django.db import models
from votos.models import Usuario, Cualidad
from django.contrib.auth.models import User



class Candidato(models.Model):
    idCandidato = models.AutoField(primary_key=True)
    idUsuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, null=True, blank=True, related_name='candidatos_app')

    
    estado = models.CharField(max_length=50, default='Candidato')
    

    propuesta = models.TextField(blank=True, null=True)
    foto = models.ImageField(upload_to='candidatos/', blank=True, null=True)
    cualidades = models.ManyToManyField(Cualidad, blank=True)

    @property
    def nombre_candidato(self):
        return self.usuario.nombre  # o el campo correspondiente en votos_usuario

    @property
    def numero_ficha(self):
        return self.usuario.Ficha.numeroFicha  # o como esté definido

    @property
    def foto_url(self):
        if self.foto and hasattr(self.foto, 'url'):
            return self.foto.url
        return '/static/img/default-user.png'

    def __str__(self):
        return self.usuario.nombre

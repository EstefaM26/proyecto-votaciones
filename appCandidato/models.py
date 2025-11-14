# from django.db import models
# from votos.models import Usuario, Postulacion, Cualidad

# class Candidato(models.Model):
#     usuario = models.OneToOneField(
#         Usuario,
#         on_delete=models.CASCADE,
#         related_name="candidato_perfil"
#     )
#     nombre_candidato = models.CharField(max_length=100)
#     propuesta = models.TextField(blank=True, null=True)
#     foto = models.ImageField(upload_to='fotos_candidatos/', blank=True, null=True)
#     vacante = models.ForeignKey(Postulacion, on_delete=models.SET_NULL, null=True, blank=True, related_name="vacantes_candidatos")
#     cualidades = models.ManyToManyField(Cualidad, blank=True)
#     fecha_registro = models.DateTimeField(auto_now_add=True)
#     fin_postulacion = models.DateField(null=True, blank=True)

#     def __str__(self):
#         return self.nombre_candidato or f"Candidato {self.usuario.nombres_usuario}"

from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

app_name = 'appCandidato'
urlpatterns = [
    
   
    
    

    path('detalle-candidato/<int:idCandidato>/', views.detalles_candidato, name='detalles_candidato'),
    path('volver-candidato/', views.volver_candidato, name='volver_candidato'),
    
    
    
    
]  + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

""" 
    path('registro_informacion/', views.registro_informacion, name='registro_informacion'),
    path('mis-propuestas/', views.mis_propuestas, name='mis_propuestas'),
    path('propuesta/crear/', views.crear_propuesta, name='crear_propuesta'),
    path('propuesta/editar/<int:id_propuesta>/', views.editar_propuesta, name='editar_propuesta'),
    path('propuesta/eliminar/<int:id_propuesta>/', views.eliminar_propuesta, name='eliminar_propuesta'),
    path('no-autorizado/', views.no_autorizado, name='no_autorizado'),
    path('validar_mi_informacion/', views.validar_mi_informacion, name='validar_mi_informacion'),
    path('prueba_autenticacion/', views.prueba_autenticacion),
    

    path('volver-candidato/', views.volver_candidato, name='volver_candidato'),

    path('candidato/registro_informacion/actualizar_perfil/', views.actualizar_perfil, name='actualizar_perfil'),
""" 
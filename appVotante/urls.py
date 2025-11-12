from django.urls import path
from . import views

app_name = 'appVotante'

urlpatterns = [
    path('login-votante/', views.login_votante, name='login_votante'),
    path('enviar-token-correo/', views.enviar_token_correo, name='enviar_token_correo'),
    path('validar-token/', views.validar_token, name='validar_token'),
    path('panel/', views.votante_view, name='panel_votante'),
    path('votar/<int:idCandidato>/', views.votar, name='votar'),
    path('no-autorizado/', views.no_autorizado, name='no_autorizado'),
]


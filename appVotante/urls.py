from django.urls import path
from . import views
from .views import votante_view

app_name = 'appVotante'

urlpatterns = [
    path('votante/', votante_view, name='votantes'),
    path('votar/<int:idCandidato>/', views.votar, name='votar'),
    path('', views.votante_view, name='panel_votante'),
    path('no-autorizado/', views.no_autorizado, name='no_autorizado'),
]

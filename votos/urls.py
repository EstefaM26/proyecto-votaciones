from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # tus rutas aquí
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='inicio'),
    path('login/', views.login_votante, name='login_votante'),
    path('logout/', views.logout_view, name='logout'),
    path('detalles_candidato/<int:idCandidato>/', views.detalles_candidato, name='detalles_candidato'),
    path('no-autorizado/', views.no_autorizado, name='no_autorizado'),
    


    # Rutas para cada aplicación con prefijos claros
    path('gestor/', include(('appGestor.urls', 'appGestor'), namespace='appGestor')),
    path('candidato/', include(('appCandidato.urls', 'appCandidato'), namespace='appCandidato')),
    path('votante/', include(('appVotante.urls', 'appVotante'), namespace='appVotante')),
]



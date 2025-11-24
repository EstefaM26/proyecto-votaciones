from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views  # tus vistas del index, logout, etc.

from django.conf.urls import handler404, handler500





urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='inicio'),
    path('no-autorizado/', views.no_autorizado, name='no_autorizado'),
    path('gestor/', include(('appGestor.urls', 'appGestor'), namespace='appGestor')),
    path('candidato/', include(('appCandidato.urls', 'appCandidato'), namespace='appCandidato')),
    path('votante/', include(('appVotante.urls', 'appVotante'), namespace='appVotante')),
]

# 👇 AGREGAR ESTO ES OBLIGATORIO PARA ARCHIVOS SUBIDOS
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "votos.views.error_404"
handler500 = "votos.views.error_500"




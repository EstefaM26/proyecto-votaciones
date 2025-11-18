from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views  # tus vistas del index, logout, etc.
from appCandidato.views import detalles_candidato



urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='inicio'),
    path('no-autorizado/', views.no_autorizado, name='no_autorizado'),
    

    # 👇 Enlaces a las apps con prefijos y namespaces
    path('gestor/', include(('appGestor.urls', 'appGestor'), namespace='appGestor')),
    path('candidato/', include(('appCandidato.urls', 'appCandidato'), namespace='appCandidato')),
    path('votante/', include(('appVotante.urls', 'appVotante'), namespace='appVotante')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)




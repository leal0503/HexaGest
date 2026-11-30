
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from usuarios import views as usuarios_views

urlpatterns = [
    path('', lambda request: redirect('usuarios:iniciar_sesion')),
    path('admin/logout/', usuarios_views.cerrar_sesion, name='cerrar_sesion_admin'),
    path('admin/', admin.site.urls),

    path('usuarios/', include('usuarios.urls')),
    path('permisos/', include('permisos.urls')),
    path('areas/', include('areas.urls')),
    path('gastos/', include('gastos.urls')),
    path('aprobaciones/', include('aprobaciones.urls')),
    path('presupuestos/', include('presupuestos.urls')),
    path('ejecucion/', include('ejecucion.urls')),
    path('reportes/', include('reportes.urls')),
]



from django.urls import path
from . import views

app_name = 'gastos'

urlpatterns = [
    path(
        'crear/',
        views.crear_solicitud,
        name='crear_solicitud'
    ),

    path(
        'mis-solicitudes/',
        views.mis_solicitudes,
        name='mis_solicitudes'
    ),
]

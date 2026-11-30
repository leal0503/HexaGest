from django.urls import path
from . import views

app_name = 'aprobaciones'

urlpatterns = [
    path(
        'solicitudes-pendientes/',
        views.solicitudes_pendientes,
        name='solicitudes_pendientes'
    ),

    path(
        'decidir/<int:solicitud_id>/',
        views.decidir_solicitud,
        name='decidir_solicitud'
    ),
]
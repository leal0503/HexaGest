
from django.urls import path
from . import views

app_name = 'presupuestos'

urlpatterns = [
    path(
        'gestionar/',
        views.gestionar_presupuestos,
        name='gestionar_presupuestos'
    ),
    path(
        'conceptos/<int:presupuesto_id>/',
        views.gestionar_conceptos,
        name='gestionar_conceptos'
    ),
    path(
        'mis-presupuestos/',
        views.mis_presupuestos,
        name='mis_presupuestos'
    ),
    path(
        'conceptos/<int:presupuesto_id>/editar/<int:concepto_id>/',
        views.editar_concepto,
        name='editar_concepto'
    ),
    path(
        'conceptos/<int:presupuesto_id>/eliminar/<int:concepto_id>/',
        views.eliminar_concepto,
        name='eliminar_concepto'
    ),

    path(
    'historial/',
    views.historial_presupuestos,
    name='historial_presupuestos'
    ),
]

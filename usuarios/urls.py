
from django.urls import path
from . import views

app_name = 'usuarios'

urlpatterns = [
    path('login/', views.iniciar_sesion, name='iniciar_sesion'),

    path('inicio/', views.inicio, name='inicio'),

    path('cerrar-sesion/', views.cerrar_sesion, name='cerrar_sesion'),

    path('crear/', views.crear_usuario, name='crear_usuario'),

    path(
        'crear-funcionario/',
        views.crear_funcionario_area,
        name='crear_funcionario_area'
    ),

    path(
        'editar-funcionario/<int:pk>/',
        views.editar_funcionario_area,
        name='editar_funcionario_area'
    ),

    path(
        'funcionarios/',
        views.listar_funcionarios_area,
        name='listar_funcionarios_area'
    ),

    path(
    'funcionarios-inactivos/',
    views.listar_funcionarios_inactivos,
    name='listar_funcionarios_inactivos'
    ),

    path(
    'desactivar-funcionario/<int:pk>/',
    views.desactivar_funcionario_area,
    name='desactivar_funcionario_area'
    ),

    path(
    'reactivar-funcionario/<int:pk>/',
    views.reactivar_funcionario_area,
    name='reactivar_funcionario_area'
    ),

    path(
    'trasladar-funcionario/<int:pk>/',
    views.trasladar_funcionario,
    name='trasladar_funcionario'
    ),
    path(
    'traslados-funcionarios/',
    views.listar_funcionarios_traslado,
    name='listar_funcionarios_traslado'
    ),
    path(
    'historial-traslados/',
    views.historial_traslados_funcionarios,
    name='historial_traslados_funcionarios'
    ),

    path(
        'gestionar-ascensos/',
        views.gestionar_ascensos,
        name='gestionar_ascensos'
    ),

    path(
        'ascender-usuario/<int:pk>/',
        views.ascender_usuario,
        name='ascender_usuario'
    ),

    path(
        'historial-ascensos/',
        views.historial_ascensos,
        name='historial_ascensos'
    ),
]


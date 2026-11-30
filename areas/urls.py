from django.urls import path
from . import views

app_name = 'areas'

urlpatterns = [
    path('', views.listar_areas, name='listar_areas'),

    path('crear/', views.crear_area, name='crear_area'),

    path(
        'editar/<int:area_id>/',
        views.editar_area,
        name='editar_area'
    ),

    path(
        'desactivar/<int:area_id>/',
        views.desactivar_area,
        name='desactivar_area'
    ),

    path(
        'reactivar/<int:area_id>/',
        views.reactivar_area,
        name='reactivar_area'
    ),

    path(
        'personal/<int:area_id>/',
        views.personal_area,
        name='personal_area'
    ),
]
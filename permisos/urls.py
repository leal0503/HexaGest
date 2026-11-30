
from django.urls import path

from . import views

app_name = 'permisos'

urlpatterns = [
    path(
        'administrar/',
        views.administrar_permisos,
        name='administrar_permisos'
    ),
]

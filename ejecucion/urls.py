
from django.urls import path
from . import views

app_name = 'ejecucion'

urlpatterns = [
    path(
        '',
        views.listar_desembolsos,
        name='listar_desembolsos'
    ),
    path(
        'registrar/',
        views.registrar_desembolso,
        name='registrar_desembolso'
    ),
]

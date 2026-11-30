
from django.urls import path
from . import views

app_name = 'reportes'

urlpatterns = [
    path(
        'financiero/',
        views.reporte_financiero,
        name='reporte_financiero'
    ),
]

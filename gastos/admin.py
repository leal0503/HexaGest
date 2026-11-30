
from django.contrib import admin
from .models import SolicitudGasto


@admin.register(SolicitudGasto)
class SolicitudGastoAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'funcionario',
        'area',
        'concepto',
        'valor_solicitado',
        'fecha_solicitud',
        'estado'
    )

    list_filter = (
        'estado',
        'area',
        'fecha_solicitud'
    )

    search_fields = (
        'funcionario__username',
        'concepto',
        'descripcion'
    )

    readonly_fields = (
        'fecha_solicitud',
    )

    ordering = ('-fecha_solicitud',)

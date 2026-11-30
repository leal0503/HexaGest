
from django.contrib import admin
from .models import (
    PresupuestoArea,
    ConceptoGasto,
    HistorialPresupuesto
)


class ConceptoGastoInline(admin.TabularInline):
    model = ConceptoGasto
    extra = 1


@admin.register(PresupuestoArea)
class PresupuestoAreaAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'area',
        'valor_asignado',
        'activo',
        'fecha_asignacion'
    )

    list_filter = ('activo', 'area')
    search_fields = ('area__nombre',)
    inlines = [ConceptoGastoInline]


@admin.register(ConceptoGasto)
class ConceptoGastoAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'nombre',
        'presupuesto',
        'valor_planificado',
        'activo'
    )

    list_filter = ('activo',)
    search_fields = ('nombre', 'presupuesto__area__nombre')


@admin.register(HistorialPresupuesto)
class HistorialPresupuestoAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'presupuesto',
        'concepto',
        'responsable',
        'accion',
        'valor_anterior',
        'valor_nuevo',
        'fecha_movimiento'
    )

    list_filter = ('accion', 'fecha_movimiento')
    search_fields = (
        'presupuesto__area__nombre',
        'responsable__username',
        'concepto__nombre'
    )

    readonly_fields = (
        'fecha_movimiento',
    )

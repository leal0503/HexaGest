from django.contrib import admin
from .models import Aprobacion


@admin.register(Aprobacion)
class AprobacionAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'solicitud',
        'responsable',
        'decision',
        'fecha_decision'
    )

    list_filter = (
        'decision',
        'fecha_decision'
    )

    search_fields = (
        'solicitud__concepto',
        'responsable__username',
        'observacion'
    )

    readonly_fields = (
        'fecha_decision',
    )

    ordering = ('-fecha_decision',)
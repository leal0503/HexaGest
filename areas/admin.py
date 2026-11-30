
from django.contrib import admin
from .models import AreaTrabajo


@admin.register(AreaTrabajo)
class AreaTrabajoAdmin(admin.ModelAdmin):

    list_display = (
        'nombre',
        'activa',
        'fecha_creacion'
    )

    search_fields = ('nombre',)

    list_filter = ('activa',)

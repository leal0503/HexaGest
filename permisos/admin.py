
from django.contrib import admin
from .models import Modulo, PermisoCargo, PermisoUsuario


@admin.register(Modulo)
class ModuloAdmin(admin.ModelAdmin):

    list_display = ('nombre', 'codigo', 'activo')
    search_fields = ('nombre', 'codigo')
    list_filter = ('activo',)


@admin.register(PermisoCargo)
class PermisoCargoAdmin(admin.ModelAdmin):

    list_display = (
        'cargo',
        'modulo',
        'consultar',
        'crear',
        'modificar',
        'eliminar'
    )

    list_filter = ('cargo', 'modulo')


@admin.register(PermisoUsuario)
class PermisoUsuarioAdmin(admin.ModelAdmin):

    list_display = (
        'usuario',
        'modulo',
        'consultar',
        'crear',
        'modificar',
        'eliminar'
    )

    list_filter = ('modulo',)
    search_fields = ('usuario__username',)

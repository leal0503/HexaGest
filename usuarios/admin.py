
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        ('Información del sistema', {
            'fields': ('cargo', 'areas')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Información del sistema', {
            'fields': ('cargo', 'areas')
        }),
    )

    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'cargo',
        'is_active'
    )

    filter_horizontal = ('areas',)

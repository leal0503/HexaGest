
from django import forms
from usuarios.models import Usuario
from .models import PermisoUsuario


def convertir_permiso(valor):
    opciones = {
        'heredar': None,
        'permitir': True,
        'denegar': False,
    }
    return opciones[valor]


def mostrar_permiso(valor):
    if valor is None:
        return 'heredar'
    if valor is True:
        return 'permitir'
    return 'denegar'


class SeleccionarUsuarioForm(forms.Form):

    usuario = forms.ModelChoiceField(
        queryset=Usuario.objects.filter(
            is_active=True
        ).order_by('username'),
        label='Seleccionar usuario',
        empty_label='Seleccione un usuario'
    )


class PermisoUsuarioForm(forms.ModelForm):

    consultar = forms.TypedChoiceField(
        choices=[
            ('heredar', 'Heredar permiso del cargo'),
            ('permitir', 'Permitir'),
            ('denegar', 'Denegar'),
        ],
        coerce=convertir_permiso,
        label='Consultar',
        required=True
    )

    crear = forms.TypedChoiceField(
        choices=[
            ('heredar', 'Heredar permiso del cargo'),
            ('permitir', 'Permitir'),
            ('denegar', 'Denegar'),
        ],
        coerce=convertir_permiso,
        label='Crear',
        required=True
    )

    modificar = forms.TypedChoiceField(
        choices=[
            ('heredar', 'Heredar permiso del cargo'),
            ('permitir', 'Permitir'),
            ('denegar', 'Denegar'),
        ],
        coerce=convertir_permiso,
        label='Modificar',
        required=True
    )

    eliminar = forms.TypedChoiceField(
        choices=[
            ('heredar', 'Heredar permiso del cargo'),
            ('permitir', 'Permitir'),
            ('denegar', 'Denegar'),
        ],
        coerce=convertir_permiso,
        label='Eliminar',
        required=True
    )

    class Meta:
        model = PermisoUsuario
        fields = [
            'consultar',
            'crear',
            'modificar',
            'eliminar'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            for campo in self.Meta.fields:
                self.initial[campo] = mostrar_permiso(
                    getattr(self.instance, campo)
                )

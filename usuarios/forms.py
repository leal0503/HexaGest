
from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Usuario
from areas.models import AreaTrabajo


class CrearUsuarioForm(UserCreationForm):

    class Meta(UserCreationForm.Meta):
        model = Usuario

        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'cargo',
            'areas'
        ]

        widgets = {
            'username': forms.TextInput(
                attrs={'class': 'form-control'}
            ),

            'first_name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),

            'last_name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),

            'email': forms.EmailInput(
                attrs={'class': 'form-control'}
            ),

            'cargo': forms.Select(
                attrs={'class': 'form-control'}
            ),

            'areas': forms.SelectMultiple(
                attrs={'class': 'form-control'}
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['areas'].queryset = AreaTrabajo.objects.filter(
            activa=True
        )

        # El Director general no puede crear otro Director general
        self.fields['cargo'].choices = [
            opcion
            for opcion in self.fields['cargo'].choices
            if opcion[0] != Usuario.Cargos.DIRECTOR_GENERAL
        ]
    def clean(self):
        datos = super().clean()

        cargo = datos.get('cargo')
        areas = datos.get('areas')

        if cargo == Usuario.Cargos.FUNCIONARIO:
            if areas is not None and areas.count() != 1:
                self.add_error(
                    'areas',
                    'Un funcionario debe tener asignada exactamente una área de trabajo.'
                )

        if cargo and areas is not None:

            areas_incompatibles = [
                area.nombre
                for area in areas
                if not area.admite_cargo(cargo)
            ]

            if areas_incompatibles:
                self.add_error(
                    'areas',
                    'El cargo seleccionado no está permitido en: '
                    + ', '.join(areas_incompatibles)
                )

        return datos
    
class CrearFuncionarioJefeForm(UserCreationForm):

    area = forms.ModelChoiceField(
        queryset=AreaTrabajo.objects.none(),
        label='Área de trabajo',
        empty_label='Seleccione un área',
        widget=forms.Select(
            attrs={'class': 'form-control'}
        )
    )

    class Meta(UserCreationForm.Meta):
        model = Usuario

        fields = [
            'username',
            'first_name',
            'last_name',
            'email'
        ]

        widgets = {
            'username': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'first_name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'last_name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'email': forms.EmailInput(
                attrs={'class': 'form-control'}
            )
        }

    def __init__(self, *args, **kwargs):
        jefe = kwargs.pop('jefe')

        super().__init__(*args, **kwargs)

        self.fields['area'].queryset = jefe.areas.filter(
            activa=True,
            cargos_permitidos__contains=[
                Usuario.Cargos.FUNCIONARIO
            ]
        )

    def save(self, commit=True):

        usuario = super().save(commit=False)

        # El jefe solamente puede crear funcionarios.
        usuario.cargo = Usuario.Cargos.FUNCIONARIO

        if commit:
            usuario.save()

            # El funcionario queda asignado a una sola área.
            usuario.areas.set([
                self.cleaned_data['area']
            ])

        return usuario

    
class EditarFuncionarioJefeForm(forms.ModelForm):

    area = forms.ModelChoiceField(
        queryset=AreaTrabajo.objects.none(),
        label='Área de trabajo',
        empty_label='Seleccione un área',
        widget=forms.Select(
            attrs={'class': 'form-control'}
        )
    )

    class Meta:
        model = Usuario

        fields = [
            'username',
            'first_name',
            'last_name',
            'email'
        ]

        widgets = {
            'username': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'first_name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'last_name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'email': forms.EmailInput(
                attrs={'class': 'form-control'}
            )
        }

    def __init__(self, *args, **kwargs):
        jefe = kwargs.pop('jefe')

        super().__init__(*args, **kwargs)

        self.fields['area'].queryset = jefe.areas.filter(
            activa=True,
            cargos_permitidos__contains=[
                Usuario.Cargos.FUNCIONARIO
            ]
        )

        if self.instance.pk:
            self.fields['area'].initial = self.instance.areas.first()

    def save(self, commit=True):

        usuario = super().save(commit=False)

        usuario.cargo = Usuario.Cargos.FUNCIONARIO

        if commit:
            usuario.save()

            usuario.areas.set([
                self.cleaned_data['area']
            ])

        return usuario




class TrasladarFuncionarioForm(forms.Form):

    area_nueva = forms.ModelChoiceField(
        queryset=AreaTrabajo.objects.none(),
        label='Nueva área de trabajo',
        empty_label='Seleccione el área de destino',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(
        self,
        *args,
        funcionario,
        areas_permitidas=None,
        **kwargs
    ):
        super().__init__(*args, **kwargs)

        self.funcionario = funcionario

        areas = AreaTrabajo.objects.filter(
            activa=True,
            cargos_permitidos__contains=[
                funcionario.cargo
            ]
        )

        if areas_permitidas is not None:
            areas = areas.filter(
                id__in=areas_permitidas.values_list('id', flat=True)
            )

        self.fields['area_nueva'].queryset = (
            areas
            .exclude(usuarios=funcionario)
            .order_by('nombre')
        )
class AscensoUsuarioForm(forms.Form):

    ASCENSOS_PERMITIDOS = {
        Usuario.Cargos.FUNCIONARIO: Usuario.Cargos.JEFE_AREA,
        Usuario.Cargos.JEFE_AREA: Usuario.Cargos.SUBDIRECTOR,
    }

    cargo_nuevo = forms.ChoiceField(
        label='Nuevo cargo',
        choices=[],
        widget=forms.Select(
            attrs={'class': 'form-control'}
        )
    )

    areas = forms.ModelMultipleChoiceField(
        queryset=AreaTrabajo.objects.none(),
        label='Áreas asignadas',
        required=True,
        widget=forms.SelectMultiple(
            attrs={'class': 'form-control'}
        )
    )

    motivo = forms.CharField(
        label='Motivo del ascenso',
        required=True,
        widget=forms.Textarea(
            attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Explique el motivo del ascenso'
            }
        )
    )

    def __init__(self, *args, usuario, **kwargs):
        super().__init__(*args, **kwargs)

        self.usuario = usuario

        cargo_permitido = self.ASCENSOS_PERMITIDOS.get(
            usuario.cargo
        )

        opciones_cargo = [
            ('', 'Seleccione el nuevo cargo')
        ]

        if cargo_permitido:
            opciones_cargo.append(
                (
                    cargo_permitido,
                    Usuario.Cargos(cargo_permitido).label
                )
            )

        self.fields['cargo_nuevo'].choices = opciones_cargo

        self.fields['cargo_nuevo'].initial = cargo_permitido

        self.fields['areas'].queryset = (
            AreaTrabajo.objects.filter(
                activa=True,
                cargos_permitidos__contains=[
                    cargo_permitido
                ]
            ).order_by('nombre')
        )

        self.fields['areas'].initial = (
            usuario.areas.filter(activa=True)
        )

        self.fields['areas'].widget = (
            forms.CheckboxSelectMultiple()
        )

        self.fields['areas'].widget.choices = (
            self.fields['areas'].choices
        )

    def clean(self):
        datos = super().clean()

        cargo_nuevo = datos.get('cargo_nuevo')
        areas = datos.get('areas')

        if not self.usuario.is_active:
            raise forms.ValidationError(
                'No se puede ascender a un usuario inactivo.'
            )

        if self.usuario.is_superuser:
            raise forms.ValidationError(
                'No se puede ascender al superusuario.'
            )

        cargo_permitido = self.ASCENSOS_PERMITIDOS.get(
            self.usuario.cargo
        )

        if not cargo_permitido:
            raise forms.ValidationError(
                'El cargo actual no tiene un ascenso habilitado.'
            )

        if cargo_nuevo and cargo_nuevo != cargo_permitido:
            self.add_error(
                'cargo_nuevo',
                'El ascenso seleccionado no está permitido.'
            )

        if areas is not None:

            if cargo_nuevo == Usuario.Cargos.JEFE_AREA:

                if areas.count() != 1:
                    self.add_error(
                        'areas',
                        'Un jefe de área debe tener exactamente '
                        'una área de trabajo asignada.'
                    )

            elif cargo_nuevo == Usuario.Cargos.SUBDIRECTOR:

                if areas.count() < 1:
                    self.add_error(
                        'areas',
                        'El subdirector debe tener al menos '
                        'una área de trabajo asignada.'
                    )

        return datos

from django import forms
from .models import AreaTrabajo
from usuarios.models import Usuario


class AreaTrabajoForm(forms.ModelForm):

    cargos_permitidos = forms.MultipleChoiceField(
        choices=Usuario.Cargos.choices,
        widget=forms.CheckboxSelectMultiple,
        required=True,
        label='Cargos permitidos en el área',
        help_text=(
            'Seleccione los cargos que pueden estar '
            'asignados a esta área de trabajo.'
        )
    )

    class Meta:
        model = AreaTrabajo

        fields = [
            'nombre',
            'descripcion',
            'cargos_permitidos',
        ]

        labels = {
            'nombre': 'Nombre del área',
            'descripcion': 'Descripción',
        }

        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. Recursos Humanos',
            }),

            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Describe las funciones del área',
            }),
        }

    def clean_cargos_permitidos(self):

        cargos = self.cleaned_data['cargos_permitidos']

        if self.instance.pk:

            usuarios_incompatibles = (
                self.instance.usuarios.exclude(
                    cargo__in=cargos
                )
            )

            if usuarios_incompatibles.exists():

                cargos_ocupados = (
                    usuarios_incompatibles
                    .order_by('cargo')
                    .values_list('cargo', flat=True)
                    .distinct()
                )

                nombres_cargos = [
                    Usuario.Cargos(cargo).label
                    for cargo in cargos_ocupados
                ]

                raise forms.ValidationError(
                    'No puede retirar los siguientes cargos '
                    'porque existen usuarios asignados al área: '
                    + ', '.join(nombres_cargos)
                )

        return cargos

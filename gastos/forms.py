
from django import forms
from .models import SolicitudGasto
from presupuestos.models import PresupuestoArea, ConceptoGasto


class SolicitudGastoForm(forms.ModelForm):

    concepto_planificado = forms.ModelChoiceField(
        queryset=ConceptoGasto.objects.none(),
        required=False,
        empty_label='Seleccione un concepto planificado',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    gasto_ocasional = forms.BooleanField(
        required=False,
        label='Registrar un gasto ocasional',
        widget=forms.CheckboxInput()
    )

    class Meta:
        model = SolicitudGasto

        fields = [
            'concepto_planificado',
             'gasto_ocasional',
             'concepto',
            'descripcion',
             'valor_solicitado'
]

        widgets = {
            'concepto': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del gasto ocasional'
            }),

            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Explique para qué necesita el dinero'
            }),

            'valor_solicitado': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'step': '0.01',
                'placeholder': 'Valor solicitado'
            })
        }

    def __init__(self, *args, **kwargs):
        self.usuario = kwargs.pop('usuario', None)
        super().__init__(*args, **kwargs)
        self.fields['concepto'].required = False

        self.fields['concepto_planificado'].queryset = (
            ConceptoGasto.objects.none()
        )

        if self.usuario:
            areas = self.usuario.areas.filter(activa=True)

            if areas.count() == 1:
                area = areas.first()

                presupuesto = PresupuestoArea.objects.filter(
                    area=area,
                    activo=True
                ).first()

                if presupuesto:
                    self.fields['concepto_planificado'].queryset = (
                        ConceptoGasto.objects.filter(
                            presupuesto=presupuesto,
                            activo=True
                        ).order_by('nombre')
                    )
                    
    def clean_valor_solicitado(self):
        valor = self.cleaned_data['valor_solicitado']

        if valor <= 0:
            raise forms.ValidationError(
                'El valor solicitado debe ser mayor que cero.'
            )

        return valor               

    def clean(self):
        datos = super().clean()

        concepto_planificado = datos.get('concepto_planificado')
        gasto_ocasional = datos.get('gasto_ocasional')
        concepto = datos.get('concepto')

        if gasto_ocasional:
            if not concepto:
                self.add_error(
                    'concepto',
                    'Escriba el nombre del gasto ocasional.'
                )

            if concepto_planificado:
                self.add_error(
                    'concepto_planificado',
                    'Para un gasto ocasional no debe seleccionar un concepto planificado.'
                )

        else:
            if not concepto_planificado:
                self.add_error(
                    'concepto_planificado',
                    'Seleccione un concepto o marque gasto ocasional.'
                )

        return datos

    def save(self, commit=True):
        solicitud = super().save(commit=False)

        if self.cleaned_data.get('gasto_ocasional'):
            solicitud.concepto_planificado = None
        else:
            concepto = self.cleaned_data['concepto_planificado']
            solicitud.concepto_planificado = concepto
            solicitud.concepto = concepto.nombre

        if commit:
            solicitud.save()

        return solicitud

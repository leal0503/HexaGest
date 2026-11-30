
from django import forms
from django.db.models import Sum

from .models import PresupuestoArea, ConceptoGasto
from areas.models import AreaTrabajo


class PresupuestoAreaForm(forms.ModelForm):

    class Meta:
        model = PresupuestoArea
        fields = ['area', 'valor_asignado']

        widgets = {
            'area': forms.Select(
                attrs={'class': 'form-control'}
            ),
            'valor_asignado': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': '1',
                    'step': '0.01',
                    'placeholder': 'Ingrese el presupuesto asignado'
                }
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['area'].queryset = AreaTrabajo.objects.filter(
            activa=True
        )

    def clean_valor_asignado(self):
        valor = self.cleaned_data['valor_asignado']

        if valor <= 0:
            raise forms.ValidationError(
                'El presupuesto debe ser mayor que cero.'
            )

        if self.instance.pk:
            from gastos.models import SolicitudGasto

            total_planificado = ConceptoGasto.objects.filter(
                presupuesto=self.instance,
                activo=True
            ).aggregate(
                total=Sum('valor_planificado')
            )['total'] or 0

            comprometido_ocasional = SolicitudGasto.objects.filter(
                area=self.instance.area,
                concepto_planificado__isnull=True,
                estado=SolicitudGasto.Estados.APROBADA
            ).aggregate(
                total=Sum('valor_solicitado')
            )['total'] or 0

            minimo_necesario = (
                total_planificado + comprometido_ocasional
            )

            if valor < minimo_necesario:
                raise forms.ValidationError(
                    'No puedes reducir el presupuesto por debajo '
                    'del valor planificado y los gastos ocasionales '
                    'aprobados. '
                    f'Valor mínimo necesario: ${minimo_necesario:,.2f}.'
                )

        return valor


class ConceptoGastoForm(forms.ModelForm):

    class Meta:
        model = ConceptoGasto
        fields = ['nombre', 'descripcion', 'valor_planificado']

        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del concepto de gasto'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descripción del concepto'
            }),
            'valor_planificado': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0.01',
                'step': '0.01',
                'placeholder': 'Valor que se planificará'
            })
        }

    def __init__(self, *args, presupuesto=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.presupuesto = presupuesto

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()

        if self.presupuesto:
            concepto_existente = ConceptoGasto.objects.filter(
                presupuesto=self.presupuesto,
                nombre__iexact=nombre
            )

            if self.instance.pk:
                concepto_existente = concepto_existente.exclude(
                    pk=self.instance.pk
                )

            if concepto_existente.exists():
                raise forms.ValidationError(
                    'Este concepto ya está registrado en el presupuesto del área.'
                )

        return nombre

    def clean_valor_planificado(self):
        valor = self.cleaned_data['valor_planificado']

        if valor <= 0:
            raise forms.ValidationError(
                'El valor planificado debe ser mayor que cero.'
            )

        if self.presupuesto:
            conceptos = ConceptoGasto.objects.filter(
                presupuesto=self.presupuesto,
                activo=True
            )

            if self.instance.pk:
                conceptos = conceptos.exclude(pk=self.instance.pk)

            total_planificado = sum(
                concepto.valor_planificado
                for concepto in conceptos
            )

            if self.instance.pk:
                from gastos.models import SolicitudGasto

                comprometido = SolicitudGasto.objects.filter(
                    concepto_planificado=self.instance,
                    estado=SolicitudGasto.Estados.APROBADA
                ).aggregate(
                    total=Sum('valor_solicitado')
                )['total'] or 0
            else:
                comprometido = 0

            if valor < comprometido:
                raise forms.ValidationError(
                    'No puedes asignar un valor inferior al dinero '
                    'comprometido en solicitudes aprobadas. '
                    f'Comprometido: ${comprometido:,.2f}.'
                )

            if total_planificado + valor > self.presupuesto.valor_asignado:
                raise forms.ValidationError(
                    'El valor supera el presupuesto disponible del área.'
                )

        return valor

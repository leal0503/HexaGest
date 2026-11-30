
from django import forms
from django.db.models import Sum

from gastos.models import SolicitudGasto
from .models import Desembolso


class DesembolsoForm(forms.ModelForm):

    class Meta:
        model = Desembolso
        fields = [
            'solicitud',
            'valor_desembolsado',
            'referencia',
            'observacion'
        ]

        widgets = {
            'solicitud': forms.Select(attrs={
                'class': 'form-control'
            }),
            'valor_desembolsado': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0.01',
                'step': '0.01',
                'placeholder': 'Valor del desembolso'
            }),
            'referencia': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de comprobante o transferencia'
            }),
            'observacion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Observaciones del desembolso'
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['solicitud'].queryset = (
            SolicitudGasto.objects.filter(
                estado=SolicitudGasto.Estados.APROBADA
            ).order_by('-fecha_solicitud')
        )

    def clean_valor_desembolsado(self):
        valor = self.cleaned_data['valor_desembolsado']

        if valor <= 0:
            raise forms.ValidationError(
                'El valor del desembolso debe ser mayor que cero.'
            )

        solicitud = self.cleaned_data.get('solicitud')

        if solicitud:
            total_desembolsado = Desembolso.objects.filter(
                solicitud=solicitud
            ).aggregate(
                total=Sum('valor_desembolsado')
            )['total'] or 0

            disponible = (
                solicitud.valor_solicitado - total_desembolsado
            )

            if valor > disponible:
                raise forms.ValidationError(
                    f'El desembolso supera el valor pendiente de pago. '
                    f'Disponible: ${disponible:,.2f}.'
                )

        return valor

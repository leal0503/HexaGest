
from django.db import models
from django.db.models import Q
from django.conf import settings
from gastos.models import SolicitudGasto


class Desembolso(models.Model):

    solicitud = models.ForeignKey(
        SolicitudGasto,
        on_delete=models.PROTECT,
        related_name='desembolsos'
    )

    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='desembolsos_realizados'
    )

    valor_desembolsado = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    fecha_desembolso = models.DateTimeField(auto_now_add=True)

    referencia = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    observacion = models.TextField(
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = 'Desembolso'
        verbose_name_plural = 'Desembolsos'
        ordering = ['-fecha_desembolso']

        constraints = [
            models.CheckConstraint(
                condition=Q(valor_desembolsado__gt=0),
                name='desembolso_valor_mayor_cero'
            )
        ]

    def __str__(self):
        return (
            f'Desembolso de la solicitud #{self.solicitud.id} '
            f'- ${self.valor_desembolsado}'
        )

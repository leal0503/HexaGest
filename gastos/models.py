
from django.db import models
from decimal import Decimal
from usuarios.models import Usuario
from areas.models import AreaTrabajo


class SolicitudGasto(models.Model):

    class Estados(models.TextChoices):
        PENDIENTE = 'PENDIENTE', 'Pendiente'
        APROBADA = 'APROBADA', 'Aprobada'
        RECHAZADA = 'RECHAZADA', 'Rechazada'

    funcionario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name='solicitudes_gasto'
    )

    area = models.ForeignKey(
        AreaTrabajo,
        on_delete=models.PROTECT,
        related_name='solicitudes_gasto'
    )

    concepto = models.CharField(
        max_length=150
    )

    concepto_planificado = models.ForeignKey(
        'presupuestos.ConceptoGasto',
        on_delete=models.PROTECT,
        related_name='solicitudes',
        blank=True,
        null=True
    )

    descripcion = models.TextField()

    valor_solicitado = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    fecha_solicitud = models.DateTimeField(
        auto_now_add=True
    )

    estado = models.CharField(
        max_length=15,
        choices=Estados.choices,
        default=Estados.PENDIENTE
    )

    @property
    def valor_aprobado(self):
        if self.estado == self.Estados.APROBADA:
            return self.valor_solicitado

        return Decimal('0.00')

    @property
    def total_desembolsado(self):
        total = self.desembolsos.aggregate(
            total=models.Sum('valor_desembolsado')
        )['total']

        return total or Decimal('0.00')

    @property
    def saldo_pendiente_desembolso(self):
        saldo = self.valor_aprobado - self.total_desembolsado
        return max(saldo, Decimal('0.00'))

    @property
    def estado_desembolso(self):
        if self.estado != self.Estados.APROBADA:
            return 'No aprobado'

        if self.total_desembolsado == Decimal('0.00'):
            return 'Pendiente de pago'

        if self.saldo_pendiente_desembolso > Decimal('0.00'):
            return 'Pago parcial'

        return 'Pagado'
    
    class Meta:
        verbose_name = 'Solicitud de gasto'
        verbose_name_plural = 'Solicitudes de gastos'
        ordering = ['-fecha_solicitud']

        constraints = [
            models.CheckConstraint(
                condition=models.Q(valor_solicitado__gt=0),
                name='solicitud_valor_mayor_cero'
            )
        ]

    def __str__(self):
        return f"Solicitud #{self.id} - {self.get_estado_display()}"

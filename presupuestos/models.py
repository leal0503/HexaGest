
from django.db import models
from django.conf import settings
from areas.models import AreaTrabajo


class PresupuestoArea(models.Model):

    area = models.ForeignKey(
        AreaTrabajo,
        on_delete=models.PROTECT,
        related_name='presupuestos'
    )

    valor_asignado = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0
    )

    fecha_asignacion = models.DateTimeField(
        auto_now_add=True
    )

    fecha_actualizacion = models.DateTimeField(
        auto_now=True
    )

    activo = models.BooleanField(
        default=True
    )

    class Meta:
        verbose_name = 'Presupuesto del área'
        verbose_name_plural = 'Presupuestos de las áreas'

    def __str__(self):
        return f'Presupuesto de {self.area}'


class ConceptoGasto(models.Model):

    presupuesto = models.ForeignKey(
        PresupuestoArea,
        on_delete=models.PROTECT,
        related_name='conceptos'
    )

    nombre = models.CharField(
        max_length=150
    )

    descripcion = models.TextField(
        blank=True,
        null=True
    )

    valor_planificado = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0
    )

    activo = models.BooleanField(
        default=True
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    fecha_actualizacion = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        verbose_name = 'Concepto de gasto'
        verbose_name_plural = 'Conceptos de gastos'
        ordering = ['nombre']
        constraints = [
            models.UniqueConstraint(
                fields=['presupuesto', 'nombre'],
                name='concepto_unico_por_presupuesto'
            )
        ]

    def __str__(self):
        return self.nombre


class HistorialPresupuesto(models.Model):

    presupuesto = models.ForeignKey(
        PresupuestoArea,
        on_delete=models.PROTECT,
        related_name='historial'
    )

    concepto = models.ForeignKey(
        ConceptoGasto,
        on_delete=models.PROTECT,
        related_name='historial',
        blank=True,
        null=True
    )

    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='cambios_presupuesto'
    )

    accion = models.CharField(
        max_length=30
    )

    valor_anterior = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        blank=True,
        null=True
    )

    valor_nuevo = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        blank=True,
        null=True
    )

    observacion = models.TextField(
        blank=True,
        null=True
    )

    fecha_movimiento = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        verbose_name = 'Historial de presupuesto'
        verbose_name_plural = 'Historial de presupuestos'
        ordering = ['-fecha_movimiento']

    def __str__(self):
        return f'{self.accion} - {self.presupuesto.area}'


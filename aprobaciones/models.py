
from django.db import models
from usuarios.models import Usuario
from gastos.models import SolicitudGasto


class Aprobacion(models.Model):

    class Decisiones(models.TextChoices):
        APROBADA = 'APROBADA', 'Aprobada'
        RECHAZADA = 'RECHAZADA', 'Rechazada'

    solicitud = models.ForeignKey(
        SolicitudGasto,
        on_delete=models.PROTECT,
        related_name='aprobaciones'
    )

    responsable = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name='aprobaciones_realizadas'
    )

    decision = models.CharField(
        max_length=15,
        choices=Decisiones.choices
    )

    fecha_decision = models.DateTimeField(
        auto_now_add=True
    )

    observacion = models.TextField(
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = 'Aprobación'
        verbose_name_plural = 'Aprobaciones'
        ordering = ['-fecha_decision']

    def __str__(self):
        return (
            f"Aprobación de solicitud #{self.solicitud.id} "
            f"- {self.get_decision_display()}"
        )

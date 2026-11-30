

from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):

    class Cargos(models.TextChoices):
        DIRECTOR_GENERAL = 'DIRECTOR_GENERAL', 'Director general'
        SUBDIRECTOR = 'SUBDIRECTOR', 'Subdirector'
        JEFE_AREA = 'JEFE_AREA', 'Jefe de área'
        FUNCIONARIO = 'FUNCIONARIO', 'Funcionario'
        CONTABLE = 'CONTABLE', 'Personal contable'

    cargo = models.CharField(
        max_length=20,
        choices=Cargos.choices,
        default=Cargos.FUNCIONARIO
    )

    areas = models.ManyToManyField(
        'areas.AreaTrabajo',
        blank=True,
        related_name='usuarios'
    )

    def __str__(self):
        return f"{self.username} - {self.get_cargo_display()}"

class HistorialTraslado(models.Model):

    funcionario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name='historial_traslados'
    )

    area_anterior = models.ForeignKey(
        'areas.AreaTrabajo',
        on_delete=models.PROTECT,
        related_name='traslados_origen'
    )

    area_nueva = models.ForeignKey(
        'areas.AreaTrabajo',
        on_delete=models.PROTECT,
        related_name='traslados_destino'
    )

    realizado_por = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        related_name='traslados_realizados'
    )

    fecha_traslado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return (
            f'{self.funcionario.username}: '
            f'{self.area_anterior} → {self.area_nueva}'
        )

    class Meta:
        verbose_name = 'Historial de traslado'
        verbose_name_plural = 'Historial de traslados'
        ordering = ['-fecha_traslado']

class HistorialCargo(models.Model):

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name='historial_cargos'
    )

    cargo_anterior = models.CharField(
        max_length=20,
        choices=Usuario.Cargos.choices
    )

    cargo_nuevo = models.CharField(
        max_length=20,
        choices=Usuario.Cargos.choices
    )

    realizado_por = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name='ascensos_realizados'
    )

    motivo = models.TextField()

    fecha_ascenso = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f'{self.usuario.username}: '
            f'{self.get_cargo_anterior_display()} → '
            f'{self.get_cargo_nuevo_display()}'
        )

    class Meta:
        verbose_name = 'Historial de cargo'
        verbose_name_plural = 'Historial de cargos'
        ordering = ['-fecha_ascenso']
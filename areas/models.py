
from django.db import models


class AreaTrabajo(models.Model):

    nombre = models.CharField(
        max_length=100,
        unique=True
    )

    descripcion = models.TextField(
        blank=True,
        null=True
    )

    activa = models.BooleanField(
        default=True
    )

    cargos_permitidos = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Cargos permitidos',
        help_text='Cargos que pueden estar asignados a esta área.'
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    def admite_cargo(self, cargo):
        return cargo in self.cargos_permitidos

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = 'Área de trabajo'
        verbose_name_plural = 'Áreas de trabajo'
        ordering = ['nombre']

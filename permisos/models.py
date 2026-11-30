
from django.conf import settings
from django.db import models
from usuarios.models import Usuario


class Modulo(models.Model):

    nombre = models.CharField(
        max_length=100,
        unique=True
    )

    codigo = models.CharField(
        max_length=50,
        unique=True
    )

    descripcion = models.TextField(
        blank=True,
        null=True
    )

    activo = models.BooleanField(
        default=True
    )

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = 'Módulo'
        verbose_name_plural = 'Módulos'
        ordering = ['nombre']


class PermisoCargo(models.Model):

    cargo = models.CharField(
        max_length=20,
        choices=Usuario.Cargos.choices
    )

    modulo = models.ForeignKey(
        Modulo,
        on_delete=models.CASCADE,
        related_name='permisos_cargo'
    )

    consultar = models.BooleanField(default=False)
    crear = models.BooleanField(default=False)
    modificar = models.BooleanField(default=False)
    eliminar = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.get_cargo_display()} - {self.modulo.nombre}"

    class Meta:
        verbose_name = 'Permiso por cargo'
        verbose_name_plural = 'Permisos por cargo'
        constraints = [
            models.UniqueConstraint(
                fields=['cargo', 'modulo'],
                name='unique_permiso_cargo_modulo'
            )
        ]


class PermisoUsuario(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='permisos_personalizados'
    )

    modulo = models.ForeignKey(
        Modulo,
        on_delete=models.CASCADE,
        related_name='permisos_personalizados'
    )

    consultar = models.BooleanField(null=True, blank=True)
    crear = models.BooleanField(null=True, blank=True)
    modificar = models.BooleanField(null=True, blank=True)
    eliminar = models.BooleanField(null=True, blank=True)

    def __str__(self):
        return f"{self.usuario.username} - {self.modulo.nombre}"

    class Meta:
        verbose_name = 'Permiso personalizado'
        verbose_name_plural = 'Permisos personalizados'
        constraints = [
            models.UniqueConstraint(
                fields=['usuario', 'modulo'],
                name='unique_permiso_usuario_modulo'
            )
        ]

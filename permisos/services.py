
from .models import Modulo, PermisoCargo, PermisoUsuario
from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

def tiene_permiso(usuario, codigo_modulo, accion):

    acciones_validas = [
        'consultar',
        'crear',
        'modificar',
        'eliminar'
    ]

    if accion not in acciones_validas:
        return False

    if not usuario.is_authenticated:
        return False

    if usuario.is_superuser:
        return True

    modulo = Modulo.objects.filter(
        codigo=codigo_modulo,
        activo=True
    ).first()

    if modulo is None:
        return False

    permiso_personalizado = PermisoUsuario.objects.filter(
        usuario=usuario,
        modulo=modulo
    ).first()

    if permiso_personalizado is not None:
        valor_personalizado = getattr(
            permiso_personalizado,
            accion
        )

        if valor_personalizado is not None:
            return valor_personalizado

    permiso_cargo = PermisoCargo.objects.filter(
        cargo=usuario.cargo,
        modulo=modulo
    ).first()

    if permiso_cargo is None:
        return False

    return getattr(permiso_cargo, accion)


def permiso_requerido(codigo_modulo, accion):

    def decorador(view_func):

        @wraps(view_func)
        @login_required
        def comprobar_permiso(request, *args, **kwargs):

            if not tiene_permiso(
                request.user,
                codigo_modulo,
                accion
            ):
                raise PermissionDenied

            return view_func(request, *args, **kwargs)

        return comprobar_permiso

    return decorador

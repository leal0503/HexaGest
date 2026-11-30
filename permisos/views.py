from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import render, redirect

from usuarios.models import Usuario
from .models import Modulo, PermisoCargo, PermisoUsuario
from .forms import SeleccionarUsuarioForm, PermisoUsuarioForm

def es_director_general(user):
    return (
        user.is_authenticated
        and user.cargo == Usuario.Cargos.DIRECTOR_GENERAL
    )

def director_general_requerido(view_func):

    @wraps(view_func)
    @login_required
    def comprobar_usuario(request, *args, **kwargs):

        if not es_director_general(request.user):
            raise PermissionDenied

        return view_func(request, *args, **kwargs)

    return comprobar_usuario

@director_general_requerido

def administrar_permisos(request):

    formulario_usuario = SeleccionarUsuarioForm()
    usuario_seleccionado = None
    permisos = []

    if request.method == 'POST':

        formulario_usuario = SeleccionarUsuarioForm({
            'usuario': request.POST.get('usuario')
        })

        if formulario_usuario.is_valid():

            usuario_seleccionado = formulario_usuario.cleaned_data['usuario']

            modulos = Modulo.objects.filter(
                activo=True
            ).order_by('nombre')

            formularios = []
            todos_validos = True

            for modulo in modulos:

                permiso, creado = PermisoUsuario.objects.get_or_create(
                    usuario=usuario_seleccionado,
                    modulo=modulo
                )

                formulario = PermisoUsuarioForm(
                    request.POST,
                    instance=permiso,
                    prefix=str(modulo.id)
                )

                if not formulario.is_valid():
                    todos_validos = False

                formularios.append((modulo, permiso, formulario))

            if todos_validos:

                with transaction.atomic():
                    for modulo, permiso, formulario in formularios:
                        formulario.save()

                messages.success(
                    request,
                    'Los permisos se guardaron correctamente.'
                )

                return redirect(
                    f"{request.path}?usuario={usuario_seleccionado.pk}"
                )

            messages.error(
                request,
                'No se pudieron guardar los permisos. Revisa los datos.'
            )

            for modulo, permiso, formulario in formularios:
                permisos.append({
                    'modulo': modulo,
                    'personalizado': permiso,
                    'cargo': PermisoCargo.objects.filter(
                        cargo=usuario_seleccionado.cargo,
                        modulo=modulo
                    ).first(),
                    'formulario': formulario
                })

        else:
            messages.error(
                request,
                'Selecciona un usuario válido.'
            )

    elif request.method == 'GET':

        formulario_usuario = SeleccionarUsuarioForm(request.GET or None)

        if formulario_usuario.is_valid():

            usuario_seleccionado = formulario_usuario.cleaned_data['usuario']

            modulos = Modulo.objects.filter(
                activo=True
            ).order_by('nombre')

            for modulo in modulos:

                permiso, creado = PermisoUsuario.objects.get_or_create(
                    usuario=usuario_seleccionado,
                    modulo=modulo
                )

                permisos.append({
                    'modulo': modulo,
                    'personalizado': permiso,
                    'cargo': PermisoCargo.objects.filter(
                        cargo=usuario_seleccionado.cargo,
                        modulo=modulo
                    ).first(),
                    'formulario': PermisoUsuarioForm(
                        instance=permiso,
                        prefix=str(modulo.id)
                    )
                })

    return render(
        request,
        'permisos/administrar_permisos.html',
        {
            'formulario_usuario': formulario_usuario,
            'usuario_seleccionado': usuario_seleccionado,
            'permisos': permisos,
        }
    )

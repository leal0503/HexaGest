from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import render, redirect
from .models import Usuario, HistorialTraslado, HistorialCargo
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from permisos.services import permiso_requerido, tiene_permiso
from django.db import transaction
from .forms import (
    CrearUsuarioForm,
    CrearFuncionarioJefeForm,
    EditarFuncionarioJefeForm,
    TrasladarFuncionarioForm,
    AscensoUsuarioForm
)
from django.shortcuts import render, redirect, get_object_or_404
from django.core.exceptions import PermissionDenied
from django.views.decorators.http import require_POST
from permisos.models import PermisoUsuario
from areas.models import AreaTrabajo

def redirigir_segun_cargo(usuario):

    # El superusuario entra al administrador de Django
    if usuario.is_superuser:
        return redirect('/admin/')

    # Todos los cargos empresariales ingresan a su inicio
    return redirect('usuarios:inicio')


def iniciar_sesion(request):

    if request.user.is_authenticated:
        return redirigir_segun_cargo(request.user)

    if request.method == 'POST':

        formulario = AuthenticationForm(
            request,
            data=request.POST
        )

        if formulario.is_valid():
            usuario = formulario.get_user()
            login(request, usuario)

            return redirigir_segun_cargo(usuario)

    else:
        formulario = AuthenticationForm()

    return render(
        request,
        'usuarios/iniciar_sesion.html',
        {'formulario': formulario}
    )



@login_required
def inicio(request):

    usuario = request.user

    # Determinar las áreas que puede visualizar
    if usuario.cargo == Usuario.Cargos.DIRECTOR_GENERAL:

        areas_asignadas = AreaTrabajo.objects.filter(
            activa=True
        ).order_by('nombre')

    else:

        areas_asignadas = usuario.areas.filter(
            activa=True
        ).order_by('nombre')

    # Verificar el cargo y el permiso efectivo
    puede_consultar_personal = (
        usuario.cargo in [
            Usuario.Cargos.DIRECTOR_GENERAL,
            Usuario.Cargos.SUBDIRECTOR,
            Usuario.Cargos.JEFE_AREA
        ]
        and tiene_permiso(
            usuario,
            'usuarios',
            'consultar'
        )
    )

    contexto = {
        'areas_asignadas': areas_asignadas,
        'total_areas': areas_asignadas.count(),
        'puede_consultar_personal': puede_consultar_personal,
    }

    return render(
        request,
        'usuarios/inicio.html',
        contexto
    )


def cerrar_sesion(request):
    logout(request)
    return redirect('usuarios:iniciar_sesion')

@login_required
@permiso_requerido('usuarios', 'crear')
def crear_usuario(request):

    if request.user.cargo != Usuario.Cargos.DIRECTOR_GENERAL:
        raise PermissionDenied

    if request.method == 'POST':
        formulario = CrearUsuarioForm(request.POST)

        if formulario.is_valid():
            usuario = formulario.save()

            messages.success(
                request,
                f'El usuario {usuario.username} fue creado correctamente.'
            )

            return redirect('usuarios:crear_usuario')

    else:
        formulario = CrearUsuarioForm()

    return render(
        request,
        'usuarios/crear_usuario.html',
        {'formulario': formulario}
    )


@login_required
@permiso_requerido('usuarios', 'crear')
def crear_funcionario_area(request):

    if request.user.cargo != Usuario.Cargos.JEFE_AREA:
        raise PermissionDenied

    areas = request.user.areas.filter(activa=True)

    if not areas.exists():
        messages.error(
            request,
            'No tienes áreas de trabajo asignadas.'
        )
        return redirect('usuarios:inicio')

    if request.method == 'POST':
        formulario = CrearFuncionarioJefeForm(
            request.POST,
            jefe=request.user
        )

        if formulario.is_valid():
            usuario = formulario.save()

            messages.success(
                request,
                f'El funcionario {usuario.username} '
                'fue creado correctamente.'
            )

            return redirect('usuarios:crear_funcionario_area')

    else:
        formulario = CrearFuncionarioJefeForm(
            jefe=request.user
        )

    return render(
        request,
        'usuarios/crear_funcionario_area.html',
        {'formulario': formulario}
    )

@login_required
@permiso_requerido('usuarios', 'modificar')
def editar_funcionario_area(request, pk):

    if request.user.cargo != Usuario.Cargos.JEFE_AREA:
        raise PermissionDenied

    areas = request.user.areas.filter(activa=True)

    funcionario = get_object_or_404(
        Usuario.objects.filter(
            cargo=Usuario.Cargos.FUNCIONARIO,
            areas__in=areas
        ).distinct(),
        pk=pk
    )

    if request.method == 'POST':
        formulario = EditarFuncionarioJefeForm(
            request.POST,
            instance=funcionario,
            jefe=request.user
        )

        if formulario.is_valid():
            formulario.save()

            messages.success(
                request,
                'Los datos del funcionario se actualizaron correctamente.'
            )

            return redirect('usuarios:inicio')

    else:
        formulario = EditarFuncionarioJefeForm(
            instance=funcionario,
            jefe=request.user
        )

    return render(
        request,
        'usuarios/editar_funcionario_area.html',
        {'formulario': formulario, 'funcionario': funcionario}
    )

@login_required
@permiso_requerido('usuarios', 'consultar')
def listar_funcionarios_area(request):

    if request.user.cargo != Usuario.Cargos.JEFE_AREA:
        raise PermissionDenied

    areas = request.user.areas.filter(activa=True)

    funcionarios = Usuario.objects.filter(
    cargo=Usuario.Cargos.FUNCIONARIO,
    areas__in=areas,
    is_active=True
    ).distinct().order_by('first_name', 'last_name')
    
    return render(
        request,
        'usuarios/listar_funcionarios_area.html',
        {'funcionarios': funcionarios}
    )

@login_required
@permiso_requerido('usuarios', 'eliminar')
@require_POST
def desactivar_funcionario_area(request, pk):

    if request.user.cargo != Usuario.Cargos.JEFE_AREA:
        raise PermissionDenied

    areas = request.user.areas.filter(activa=True)

    funcionario = get_object_or_404(
        Usuario.objects.filter(
            cargo=Usuario.Cargos.FUNCIONARIO,
            areas__in=areas,
            is_active=True
        ).distinct(),
        pk=pk
    )

    funcionario.is_active = False
    funcionario.save(update_fields=['is_active'])

    messages.success(
        request,
        f'El funcionario {funcionario.username} fue desactivado correctamente.'
    )

    return redirect('usuarios:listar_funcionarios_area')


@login_required
@permiso_requerido('usuarios', 'consultar')
def listar_funcionarios_inactivos(request):

    if request.user.cargo != Usuario.Cargos.JEFE_AREA:
        raise PermissionDenied

    areas = request.user.areas.filter(activa=True)

    funcionarios = Usuario.objects.filter(
        cargo=Usuario.Cargos.FUNCIONARIO,
        areas__in=areas,
        is_active=False
    ).distinct().order_by('first_name', 'last_name')

    return render(
        request,
        'usuarios/listar_funcionarios_inactivos.html',
        {'funcionarios': funcionarios}
    )

@login_required
@permiso_requerido('usuarios', 'modificar')
@require_POST
def reactivar_funcionario_area(request, pk):

    if request.user.cargo != Usuario.Cargos.JEFE_AREA:
        raise PermissionDenied

    areas = request.user.areas.filter(activa=True)

    funcionario = get_object_or_404(
        Usuario.objects.filter(
            cargo=Usuario.Cargos.FUNCIONARIO,
            areas__in=areas,
            is_active=False
        ).distinct(),
        pk=pk
    )

    funcionario.is_active = True
    funcionario.save(update_fields=['is_active'])

    messages.success(
        request,
        f'El funcionario {funcionario.username} fue reactivado correctamente.'
    )

    return redirect('usuarios:listar_funcionarios_inactivos')


@login_required
@permiso_requerido('usuarios', 'modificar')
@require_POST
def trasladar_funcionario(request, pk):

    if request.user.cargo not in [
        Usuario.Cargos.DIRECTOR_GENERAL,
        Usuario.Cargos.SUBDIRECTOR
    ]:
        raise PermissionDenied

    funcionario = get_object_or_404(
        Usuario,
        pk=pk,
        cargo=Usuario.Cargos.FUNCIONARIO,
        is_active=True,
        is_superuser=False
    )

    areas_actuales = funcionario.areas.all()

    if areas_actuales.count() != 1:
        messages.error(
            request,
            'No se puede trasladar al funcionario porque '
            'no tiene exactamente un área asignada.'
        )
        return redirect('usuarios:listar_funcionarios_traslado')

    area_anterior = areas_actuales.first()

    # El Subdirector solo puede trasladar funcionarios
    # que pertenezcan a las áreas que tiene asignadas.
    if request.user.cargo == Usuario.Cargos.SUBDIRECTOR:

        areas_permitidas = request.user.areas.filter(activa=True)

        if not areas_permitidas.filter(
            id=area_anterior.id
        ).exists():

            raise PermissionDenied

    else:
        # El Director general puede trasladar entre todas
        # las áreas activas.
        areas_permitidas = None

    formulario = TrasladarFuncionarioForm(
        request.POST,
        funcionario=funcionario,
        areas_permitidas=areas_permitidas
    )

    if formulario.is_valid():

        area_nueva = formulario.cleaned_data['area_nueva']

        with transaction.atomic():

            HistorialTraslado.objects.create(
                funcionario=funcionario,
                area_anterior=area_anterior,
                area_nueva=area_nueva,
                realizado_por=request.user
            )

            funcionario.areas.set([area_nueva])

        messages.success(
            request,
            f'El funcionario {funcionario.username} '
            f'fue trasladado de {area_anterior.nombre} '
            f'a {area_nueva.nombre} correctamente.'
        )

    else:
        messages.error(
            request,
            'No fue posible realizar el traslado. '
            'Verifica el área seleccionada.'
        )

    return redirect('usuarios:listar_funcionarios_traslado')


@login_required
@permiso_requerido('usuarios', 'consultar')
def listar_funcionarios_traslado(request):

    if request.user.cargo not in [
        Usuario.Cargos.DIRECTOR_GENERAL,
        Usuario.Cargos.SUBDIRECTOR
    ]:
        raise PermissionDenied

    if request.user.cargo == Usuario.Cargos.SUBDIRECTOR:

        areas_permitidas = request.user.areas.filter(activa=True)

        funcionarios = Usuario.objects.filter(
            cargo=Usuario.Cargos.FUNCIONARIO,
            is_active=True,
            is_superuser=False,
            areas__in=areas_permitidas
        ).distinct()
        
    else:

         areas_permitidas = None

         funcionarios = Usuario.objects.filter(
            cargo=Usuario.Cargos.FUNCIONARIO,
            is_active=True,
            is_superuser=False
        )

    funcionarios = funcionarios.prefetch_related(
        'areas'
    ).order_by(
        'first_name',
        'last_name'
    )

    funcionarios_con_formularios = []

    for funcionario in funcionarios:

        formulario = TrasladarFuncionarioForm(
            funcionario=funcionario,
            areas_permitidas=areas_permitidas
        )

        funcionarios_con_formularios.append({
            'funcionario': funcionario,
            'formulario': formulario
        })

    return render(
        request,
        'usuarios/traslados_funcionarios.html',
        {
            'funcionarios_con_formularios':
                funcionarios_con_formularios
        }
    )

@login_required
@permiso_requerido('usuarios', 'consultar')
def historial_traslados_funcionarios(request):

    if request.user.cargo != Usuario.Cargos.DIRECTOR_GENERAL:
        raise PermissionDenied

    traslados = HistorialTraslado.objects.select_related(
        'funcionario',
        'area_anterior',
        'area_nueva',
        'realizado_por'
    ).all()

    return render(
        request,
        'usuarios/historial_traslados.html',
        {
            'traslados': traslados
        }
    )
@login_required
@permiso_requerido('usuarios', 'consultar')
def gestionar_ascensos(request):

    if request.user.cargo != Usuario.Cargos.DIRECTOR_GENERAL:
        raise PermissionDenied

    usuarios = Usuario.objects.filter(
        is_active=True,
        is_superuser=False,
        cargo__in=[
            Usuario.Cargos.FUNCIONARIO,
            Usuario.Cargos.JEFE_AREA
        ]
    ).exclude(
        pk=request.user.pk
    ).prefetch_related(
        'areas'
    ).order_by(
        'first_name',
        'last_name',
        'username'
    )

    return render(
        request,
        'usuarios/gestionar_ascensos.html',
        {'usuarios': usuarios}
    )
@login_required
@permiso_requerido('usuarios', 'modificar')
def ascender_usuario(request, pk):

    if request.user.cargo != Usuario.Cargos.DIRECTOR_GENERAL:
        raise PermissionDenied

    if request.user.pk == pk:
        raise PermissionDenied

    usuarios_permitidos = Usuario.objects.filter(
        is_active=True,
        is_superuser=False,
        cargo__in=[
            Usuario.Cargos.FUNCIONARIO,
            Usuario.Cargos.JEFE_AREA
        ]
    )

    if request.method == 'POST':

        with transaction.atomic():

            usuario = get_object_or_404(
                usuarios_permitidos.select_for_update(),
                pk=pk
            )

            formulario = AscensoUsuarioForm(
                request.POST,
                usuario=usuario
            )

            if formulario.is_valid():

                cargo_anterior = usuario.cargo

                cargo_nuevo = formulario.cleaned_data[
                    'cargo_nuevo'
                ]

                areas = formulario.cleaned_data['areas']

                motivo = formulario.cleaned_data['motivo']

                # Actualizar el cargo del usuario.
                usuario.cargo = cargo_nuevo

                usuario.save(
                    update_fields=['cargo']
                )

                # Actualizar las áreas asignadas.
                usuario.areas.set(areas)

                # Restablecer los permisos personalizados.
                PermisoUsuario.objects.filter(
                    usuario=usuario
                ).delete()

                # Registrar el historial del ascenso.
                HistorialCargo.objects.create(
                    usuario=usuario,
                    cargo_anterior=cargo_anterior,
                    cargo_nuevo=cargo_nuevo,
                    realizado_por=request.user,
                    motivo=motivo
                )

                messages.success(
                    request,
                    f'El usuario {usuario.username} fue '
                    f'ascendido correctamente a '
                    f'{usuario.get_cargo_display()}.'
                )

                return redirect(
                    'usuarios:gestionar_ascensos'
                )

    else:

        usuario = get_object_or_404(
            usuarios_permitidos,
            pk=pk
        )

        formulario = AscensoUsuarioForm(
            usuario=usuario
        )

    return render(
        request,
        'usuarios/ascender_usuario.html',
        {
            'usuario': usuario,
            'formulario': formulario
        }
    )
@login_required
@permiso_requerido('usuarios', 'consultar')
def historial_ascensos(request):

    if request.user.cargo != Usuario.Cargos.DIRECTOR_GENERAL:
        raise PermissionDenied

    ascensos = HistorialCargo.objects.select_related(
        'usuario',
        'realizado_por'
    ).order_by(
        '-fecha_ascenso'
    )

    return render(
        request,
        'usuarios/historial_ascensos.html',
        {'ascensos': ascensos}
    )
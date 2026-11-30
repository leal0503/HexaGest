
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages

from usuarios.models import Usuario
from permisos.services import permiso_requerido

from .forms import SolicitudGastoForm
from .models import SolicitudGasto


@login_required
@permiso_requerido('gastos', 'crear')
def crear_solicitud(request):

    if request.user.cargo != Usuario.Cargos.FUNCIONARIO:
        messages.error(
            request,
            'Solo los funcionarios pueden registrar solicitudes de gastos.'
        )
        return redirect('usuarios:inicio')

    areas = request.user.areas.filter(activa=True)

    if areas.count() != 1:
        messages.error(
            request,
            'No tienes un área de trabajo asignada correctamente. Comunícate con el administrador.'
        )
        return redirect('usuarios:inicio')

    area = areas.first()

    if request.method == 'POST':
        formulario = SolicitudGastoForm(
            request.POST,
            usuario=request.user
        )

        if formulario.is_valid():
            solicitud = formulario.save(commit=False)
            solicitud.funcionario = request.user
            solicitud.area = area
            solicitud.save()

            messages.success(
                request,
                'La solicitud de gasto se registró correctamente.'
            )

            return redirect('gastos:crear_solicitud')

    else:
        formulario = SolicitudGastoForm(
            usuario=request.user
        )

    return render(
        request,
        'gastos/crear_solicitud.html',
        {
            'formulario': formulario,
            'area': area
        }
    )


@login_required
@permiso_requerido('gastos', 'consultar')
def mis_solicitudes(request):

    solicitudes = SolicitudGasto.objects.filter(
        funcionario=request.user
    ).select_related('area')

    return render(
        request,
        'gastos/mis_solicitudes.html',
        {'solicitudes': solicitudes}
    )

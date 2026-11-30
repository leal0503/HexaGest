
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect
from django.db.models import Sum

from usuarios.models import Usuario
from permisos.services import permiso_requerido
from gastos.models import SolicitudGasto
from .models import Desembolso
from .forms import DesembolsoForm
from django.db import transaction


@login_required
@permiso_requerido('ejecucion', 'consultar')
def listar_desembolsos(request):
    if request.user.cargo != Usuario.Cargos.CONTABLE:
        raise PermissionDenied

    desembolsos = Desembolso.objects.select_related(
        'solicitud',
        'responsable',
        'solicitud__funcionario',
        'solicitud__area'
    ).order_by('-fecha_desembolso')

    solicitudes = SolicitudGasto.objects.filter(
        estado=SolicitudGasto.Estados.APROBADA
    ).select_related(
        'funcionario',
        'area'
    ).order_by('-fecha_solicitud')

    return render(
        request,
        'ejecucion/listar_desembolsos.html',
        {
            'desembolsos': desembolsos,
            'solicitudes': solicitudes
        }
    )


@login_required
@permiso_requerido('ejecucion', 'crear')
def registrar_desembolso(request):

    if request.user.cargo != Usuario.Cargos.CONTABLE:
        raise PermissionDenied

    if request.method == 'POST':
        formulario = DesembolsoForm(request.POST)

        if formulario.is_valid():
            desembolso = formulario.save(commit=False)
            desembolso.responsable = request.user
            desembolso.save()

            messages.success(
                request,
                'El desembolso se registró correctamente.'
            )

            return redirect('ejecucion:listar_desembolsos')

    e@login_required
@permiso_requerido('ejecucion', 'crear')
def registrar_desembolso(request):

    if request.user.cargo != Usuario.Cargos.CONTABLE:
        raise PermissionDenied

    if request.method == 'POST':
        formulario = DesembolsoForm(request.POST)

        if formulario.is_valid():

            with transaction.atomic():

                desembolso = formulario.save(commit=False)

                solicitud = SolicitudGasto.objects.select_for_update().get(
                    pk=desembolso.solicitud_id
                )

                if solicitud.estado != SolicitudGasto.Estados.APROBADA:
                    messages.error(
                        request,
                        'No puedes registrar desembolsos de solicitudes '
                        'que no estén aprobadas.'
                    )
                    return redirect('ejecucion:registrar_desembolso')

                total_desembolsado = Desembolso.objects.filter(
                    solicitud=solicitud
                ).aggregate(
                    total=Sum('valor_desembolsado')
                )['total'] or 0

                disponible = solicitud.valor_aprobado - total_desembolsado

                if desembolso.valor_desembolsado > disponible:
                    messages.error(
                        request,
                        'El desembolso supera el saldo pendiente. '
                        f'Disponible: ${disponible:,.2f}.'
                    )
                    return redirect('ejecucion:registrar_desembolso')

                desembolso.solicitud = solicitud
                desembolso.responsable = request.user
                desembolso.save()

            messages.success(
                request,
                'El desembolso se registró correctamente.'
            )

            return redirect('ejecucion:listar_desembolsos')

    else:
        formulario = DesembolsoForm()

    return render(
        request,
        'ejecucion/registrar_desembolso.html',
        {'formulario': formulario}
    )
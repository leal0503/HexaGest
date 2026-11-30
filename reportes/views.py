
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Sum
from django.shortcuts import render

from usuarios.models import Usuario
from permisos.services import permiso_requerido
from presupuestos.models import PresupuestoArea
from gastos.models import SolicitudGasto
from ejecucion.models import Desembolso


@login_required
@permiso_requerido('reportes', 'consultar')
def reporte_financiero(request):

    usuario = request.user

    # Determinar las áreas que puede consultar el usuario.
    if usuario.cargo == Usuario.Cargos.DIRECTOR_GENERAL:
        presupuestos = PresupuestoArea.objects.filter(
            activo=True,
            area__activa=True
        )

    elif usuario.cargo == Usuario.Cargos.SUBDIRECTOR:
        presupuestos = PresupuestoArea.objects.filter(
            activo=True,
            area__activa=True,
            area__in=usuario.areas.filter(activa=True)
        )

    elif usuario.cargo == Usuario.Cargos.JEFE_AREA:
        presupuestos = PresupuestoArea.objects.filter(
            activo=True,
            area__activa=True,
            area__in=usuario.areas.filter(activa=True)
        )

    elif usuario.cargo == Usuario.Cargos.CONTABLE:
        presupuestos = PresupuestoArea.objects.filter(
            activo=True,
            area__activa=True
        )

    else:
        raise PermissionDenied

    reportes = []

    for presupuesto in presupuestos.select_related('area'):

        area = presupuesto.area

        valor_asignado = presupuesto.valor_asignado

        valor_planificado = presupuesto.conceptos.filter(
            activo=True
        ).aggregate(
            total=Sum('valor_planificado')
        )['total'] or Decimal('0.00')

        solicitudes_aprobadas = SolicitudGasto.objects.filter(
            area=area,
            estado=SolicitudGasto.Estados.APROBADA
        )

        valor_comprometido = Decimal('0.00')
        valor_desembolsado = Decimal('0.00')

        for solicitud in solicitudes_aprobadas:
            valor_comprometido += solicitud.valor_aprobado
            valor_desembolsado += solicitud.total_desembolsado

        saldo_pendiente = valor_comprometido - valor_desembolsado

        saldo_presupuestal = valor_asignado - valor_planificado - (
            solicitudes_aprobadas.filter(
                concepto_planificado__isnull=True
            ).aggregate(
                total=Sum('valor_solicitado')
            )['total'] or Decimal('0.00')
        )

        saldo_presupuestal = max(
            saldo_presupuestal,
            Decimal('0.00')
        )

        reportes.append({
            'area': area,
            'valor_asignado': valor_asignado,
            'valor_planificado': valor_planificado,
            'valor_comprometido': valor_comprometido,
            'valor_desembolsado': valor_desembolsado,
            'saldo_pendiente': saldo_pendiente,
            'saldo_presupuestal': saldo_presupuestal,
        })

    return render(
        request,
        'reportes/reporte_financiero.html',
        {
            'reportes': reportes
        }
    )

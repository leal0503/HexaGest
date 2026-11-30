from django.db.models import Sum
from presupuestos.models import PresupuestoArea, ConceptoGasto

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from usuarios.models import Usuario
from gastos.models import SolicitudGasto
from permisos.services import permiso_requerido
from .models import Aprobacion


@login_required
@permiso_requerido('aprobaciones', 'consultar')
def solicitudes_pendientes(request):

    if request.user.cargo != Usuario.Cargos.JEFE_AREA:
        raise PermissionDenied

    solicitudes = SolicitudGasto.objects.filter(
        area__in=request.user.areas.filter(activa=True),
        estado=SolicitudGasto.Estados.PENDIENTE
    ).select_related(
        'funcionario',
        'area'
    ).order_by(
        '-fecha_solicitud'
    )

    return render(
        request,
        'aprobaciones/solicitudes_pendientes.html',
        {'solicitudes': solicitudes}
    )



@login_required
@permiso_requerido('aprobaciones', 'modificar')
@require_POST
def decidir_solicitud(request, solicitud_id):

    if request.user.cargo != Usuario.Cargos.JEFE_AREA:
        raise PermissionDenied

    decision = request.POST.get('decision')
    observacion = request.POST.get('observacion', '').strip()

    if decision not in [
        Aprobacion.Decisiones.APROBADA,
        Aprobacion.Decisiones.RECHAZADA
    ]:
        messages.error(request, 'La decisión seleccionada no es válida.')
        return redirect('aprobaciones:solicitudes_pendientes')

    if decision == 'RECHAZADA' and not observacion:
        messages.error(request, 'Debes escribir el motivo del rechazo.')
        return redirect('aprobaciones:solicitudes_pendientes')

    with transaction.atomic():

        solicitud = get_object_or_404(
            SolicitudGasto.objects.select_for_update(),
            pk=solicitud_id
        )

        if not request.user.areas.filter(
            id=solicitud.area_id,
            activa=True
        ).exists():
            raise PermissionDenied

        if solicitud.estado != SolicitudGasto.Estados.PENDIENTE:
            messages.error(request, 'Esta solicitud ya fue atendida.')
            return redirect('aprobaciones:solicitudes_pendientes')
            
        if not solicitud.area.activa:
            messages.error(
                request,
                'No puedes aprobar solicitudes de un área inactiva.'
            )
            return redirect('aprobaciones:solicitudes_pendientes')

        if decision == Aprobacion.Decisiones.APROBADA:

            presupuesto = PresupuestoArea.objects.select_for_update().filter(
                area=solicitud.area,
                activo=True
            ).first()

            if not presupuesto:
                messages.error(
                    request,
                    'El área no tiene un presupuesto activo.'
                )
                return redirect('aprobaciones:solicitudes_pendientes')

            # CASO 1: Solicitud de un concepto planificado

            if solicitud.concepto_planificado_id:

                concepto = ConceptoGasto.objects.select_for_update().filter(
                    pk=solicitud.concepto_planificado_id,
                    presupuesto=presupuesto
                ).first()

               
                if not concepto or not concepto.activo:
                    messages.error(
                        request,
                        'El concepto no existe, está inactivo o no pertenece '
                        'al presupuesto de esta área. No se puede aprobar esta solicitud.'
                    )
                    return redirect('aprobaciones:solicitudes_pendientes')

                comprometido = SolicitudGasto.objects.filter(
                    concepto_planificado=concepto,
                    estado=SolicitudGasto.Estados.APROBADA
                ).aggregate(
                    total=Sum('valor_solicitado')
                )['total'] or 0

                disponible = concepto.valor_planificado - comprometido

                if solicitud.valor_solicitado > disponible:
                    messages.error(
                        request,
                        f'No hay suficiente presupuesto disponible para {concepto.nombre}. '
                        f'Disponible: ${disponible:,.2f}.'
                    )
                    return redirect('aprobaciones:solicitudes_pendientes')

            # CASO 2: Solicitud de un gasto ocasional

            else:

                total_planificado = ConceptoGasto.objects.filter(
                    presupuesto=presupuesto,
                    activo=True
                ).aggregate(
                    total=Sum('valor_planificado')
                )['total'] or 0
                
                ocasionales_comprometidos = SolicitudGasto.objects.filter(
                    area=solicitud.area,
                    concepto_planificado__isnull=True,
                    estado=SolicitudGasto.Estados.APROBADA
                ).aggregate(
                    total=Sum('valor_solicitado')
                )['total'] or 0

                disponible = (
                    presupuesto.valor_asignado
                    - total_planificado
                    - ocasionales_comprometidos
                )

                if solicitud.valor_solicitado > disponible:
                    messages.error(
                        request,
                        'No hay suficiente saldo sin planificar para aprobar '
                        f'este gasto ocasional. Disponible: ${disponible:,.2f}.'
                    )
                    return redirect('aprobaciones:solicitudes_pendientes')

        # Registrar la decisión

        solicitud.estado = decision
        solicitud.save(update_fields=['estado'])

        Aprobacion.objects.create(
            solicitud=solicitud,
            responsable=request.user,
            decision=decision,
            observacion=observacion or None
        )

    messages.success(
        request,
        'La solicitud fue '
        + ('aprobada y el dinero quedó comprometido.'
           if decision == 'APROBADA' else 'rechazada.')
    )

    return redirect('aprobaciones:solicitudes_pendientes')

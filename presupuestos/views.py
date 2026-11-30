
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect

from usuarios.models import Usuario
from permisos.services import permiso_requerido, tiene_permiso
from .models import PresupuestoArea
from .forms import PresupuestoAreaForm
from django.shortcuts import get_object_or_404
from django.db import transaction

from .models import ConceptoGasto, HistorialPresupuesto
from .forms import ConceptoGastoForm
from gastos.models import SolicitudGasto


@login_required
@permiso_requerido('presupuestos', 'consultar')
def gestionar_presupuestos(request):

    if request.user.cargo != Usuario.Cargos.DIRECTOR_GENERAL:
        raise PermissionDenied

    if request.method == 'POST':

        area_id = request.POST.get('area')

        presupuesto_existente = PresupuestoArea.objects.filter(
            area_id=area_id,
            activo=True
        ).first()

        if presupuesto_existente:
            if not tiene_permiso(
                request.user,
                'presupuestos',
                'modificar'
            ):
                raise PermissionDenied

            formulario = PresupuestoAreaForm(
                request.POST,
                instance=presupuesto_existente
            )

        else:
            if not tiene_permiso(
                request.user,
                'presupuestos',
                'crear'
            ):
                raise PermissionDenied

            formulario = PresupuestoAreaForm(request.POST)

        if formulario.is_valid():
            formulario.save()

            messages.success(
                request,
                'El presupuesto del área se guardó correctamente.'
            )

            return redirect('presupuestos:gestionar_presupuestos')

    else:
        formulario = PresupuestoAreaForm()

    presupuestos = PresupuestoArea.objects.filter(
        activo=True
    ).select_related(
        'area'
    ).order_by(
        'area__nombre'
    )

    return render(
        request,
        'presupuestos/gestionar_presupuestos.html',
        {
            'formulario': formulario,
            'presupuestos': presupuestos
        }
    )

@login_required
@permiso_requerido('presupuestos', 'consultar')
def gestionar_conceptos(request, presupuesto_id):

    # Solo puede ingresar un jefe de área
    if request.user.cargo != Usuario.Cargos.JEFE_AREA:
        raise PermissionDenied

    # Buscar el presupuesto solicitado
    presupuesto = get_object_or_404(
        PresupuestoArea,
        pk=presupuesto_id,
        activo=True
    )

    # Verificar que el jefe tenga asignada esa área
    if not request.user.areas.filter(
        pk=presupuesto.area_id
    ).exists():
        raise PermissionDenied

    # Obtener los conceptos activos del presupuesto
    conceptos = ConceptoGasto.objects.filter(
        presupuesto=presupuesto,
        activo=True
    ).order_by('nombre')

    if request.method == 'POST':

        if not tiene_permiso(
            request.user,
            'presupuestos',
            'crear'
        ):
            raise PermissionDenied

        formulario = ConceptoGastoForm(
            request.POST,
            presupuesto=presupuesto
        )

        if formulario.is_valid():
            with transaction.atomic():

                concepto = formulario.save(commit=False)
                concepto.presupuesto = presupuesto
                concepto.save()

                HistorialPresupuesto.objects.create(
                    presupuesto=presupuesto,
                    concepto=concepto,
                    responsable=request.user,
                    accion='CREACION',
                    valor_anterior=None,
                    valor_nuevo=concepto.valor_planificado,
                    observacion='Creación de concepto de gasto.'
                )

            messages.success(
                request,
                'El concepto de gasto se creó correctamente.'
            )

            return redirect(
                'presupuestos:gestionar_conceptos',
                presupuesto_id=presupuesto.id
            )

    else:
        formulario = ConceptoGastoForm(
            presupuesto=presupuesto
        )

    total_planificado = sum(
        concepto.valor_planificado
        for concepto in conceptos
    )

    disponible = (
        presupuesto.valor_asignado - total_planificado
    )

    return render(
        request,
        'presupuestos/gestionar_conceptos.html',
        {
            'presupuesto': presupuesto,
            'conceptos': conceptos,
            'formulario': formulario,
            'total_planificado': total_planificado,
            'disponible': disponible,
        }
    )

@login_required
@permiso_requerido('presupuestos', 'consultar')
def mis_presupuestos(request):

    if request.user.cargo != Usuario.Cargos.JEFE_AREA:
        raise PermissionDenied

    areas_asignadas = request.user.areas.filter(
        activa=True
    )

    presupuestos = PresupuestoArea.objects.filter(
        area__in=areas_asignadas,
        activo=True
    ).select_related('area').order_by('area__nombre')

    return render(
        request,
        'presupuestos/mis_presupuestos.html',
        {
            'presupuestos': presupuestos
        }
    )

@login_required
@permiso_requerido('presupuestos', 'modificar')
def editar_concepto(request, presupuesto_id, concepto_id):

    if request.user.cargo != Usuario.Cargos.JEFE_AREA:
        raise PermissionDenied

    presupuesto = get_object_or_404(
        PresupuestoArea,
        pk=presupuesto_id,
        activo=True
    )

    if not request.user.areas.filter(pk=presupuesto.area_id).exists():
        raise PermissionDenied

    concepto = get_object_or_404(
        ConceptoGasto,
        pk=concepto_id,
        presupuesto=presupuesto,
        activo=True
    )

    if request.method == 'POST':
        formulario = ConceptoGastoForm(
            request.POST,
            instance=concepto,
            presupuesto=presupuesto
        )

        if formulario.is_valid():
            valor_anterior = concepto.valor_planificado
            nombre_anterior = concepto.nombre

            with transaction.atomic():
                concepto = formulario.save()

                HistorialPresupuesto.objects.create(
                    presupuesto=presupuesto,
                    concepto=concepto,
                    responsable=request.user,
                    accion='MODIFICACION',
                    valor_anterior=valor_anterior,
                    valor_nuevo=concepto.valor_planificado,
                    observacion=(
                        f'Modificación del concepto. '
                        f'Nombre anterior: {nombre_anterior}. '
                        f'Nombre nuevo: {concepto.nombre}.'
                    )
                )

            messages.success(
                request,
                'El concepto de gasto se modificó correctamente.'
            )

            return redirect(
                'presupuestos:gestionar_conceptos',
                presupuesto_id=presupuesto.id
            )

    else:
        formulario = ConceptoGastoForm(
            instance=concepto,
            presupuesto=presupuesto
        )

    return render(
        request,
        'presupuestos/editar_concepto.html',
        {
            'presupuesto': presupuesto,
            'concepto': concepto,
            'formulario': formulario
        }
    )


@login_required
@permiso_requerido('presupuestos', 'eliminar')
def eliminar_concepto(request, presupuesto_id, concepto_id):

    if request.user.cargo != Usuario.Cargos.JEFE_AREA:
        raise PermissionDenied

    presupuesto = get_object_or_404(
        PresupuestoArea,
        pk=presupuesto_id,
        activo=True
    )

    if not request.user.areas.filter(pk=presupuesto.area_id).exists():
        raise PermissionDenied

    concepto = get_object_or_404(
        ConceptoGasto,
        pk=concepto_id,
        presupuesto=presupuesto,
        activo=True
    )

    if request.method == 'POST':

        solicitudes_aprobadas = SolicitudGasto.objects.filter(
            concepto_planificado=concepto,
            estado=SolicitudGasto.Estados.APROBADA
        )

        for solicitud in solicitudes_aprobadas:
            if solicitud.saldo_pendiente_desembolso > 0:
                messages.error(
                    request,
                    'No puedes desactivar este concepto porque tiene '
                    'solicitudes aprobadas con dinero pendiente de desembolso.'
                )
                return redirect(
                    'presupuestos:gestionar_conceptos',
                    presupuesto_id=presupuesto.id
                )

        with transaction.atomic():

            concepto.activo = False
            concepto.save(update_fields=['activo', 'fecha_actualizacion'])

            HistorialPresupuesto.objects.create(
                presupuesto=presupuesto,
                concepto=concepto,
                responsable=request.user,
                accion='ELIMINACION',
                valor_anterior=concepto.valor_planificado,
                valor_nuevo=None,
                observacion='Desactivación del concepto de gasto.'
            )

        messages.success(
            request,
            'El concepto de gasto se desactivó correctamente.'
        )

    return redirect(
        'presupuestos:gestionar_conceptos',
        presupuesto_id=presupuesto.id
    )

@login_required
@permiso_requerido('presupuestos', 'consultar')
def historial_presupuestos(request):

    movimientos = HistorialPresupuesto.objects.select_related(
        'presupuesto__area',
        'concepto',
        'responsable'
    ).order_by('-fecha_movimiento')

    if request.user.cargo == Usuario.Cargos.DIRECTOR_GENERAL:
        pass

    elif request.user.cargo == Usuario.Cargos.JEFE_AREA:

        areas_asignadas = request.user.areas.filter(activa=True)

        movimientos = movimientos.filter(
            presupuesto__area__in=areas_asignadas
        )

    else:
        raise PermissionDenied

    return render(
        request,
        'presupuestos/historial_presupuestos.html',
        {
            'movimientos': movimientos
        }
    )

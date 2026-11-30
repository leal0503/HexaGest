
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect, get_object_or_404

from usuarios.models import Usuario
from gastos.models import SolicitudGasto
from .models import AreaTrabajo
from .forms import AreaTrabajoForm
from permisos.services import permiso_requerido
from django.db.models import Q, Count

def verificar_director_general(usuario):
    if usuario.cargo != Usuario.Cargos.DIRECTOR_GENERAL:
        raise PermissionDenied


@login_required
def listar_areas(request):

    verificar_director_general(request.user)

    areas = AreaTrabajo.objects.all().order_by('nombre')

    return render(
        request,
        'areas/listar_areas.html',
        {
            'areas': areas
        }
    )


@login_required
def crear_area(request):

    verificar_director_general(request.user)

    if request.method == 'POST':
        formulario = AreaTrabajoForm(request.POST)

        if formulario.is_valid():
            formulario.save()

            messages.success(
                request,
                'El área de trabajo se creó correctamente.'
            )

            return redirect('areas:listar_areas')

    else:
        formulario = AreaTrabajoForm()

    return render(
        request,
        'areas/crear_area.html',
        {
            'formulario': formulario
        }
    )

@login_required
def editar_area(request, area_id):

    verificar_director_general(request.user)

    area = get_object_or_404(AreaTrabajo, id=area_id)

    if request.method == 'POST':
        formulario = AreaTrabajoForm(
            request.POST,
            instance=area
        )

        if formulario.is_valid():
            formulario.save()

            messages.success(
                request,
                'El área de trabajo se actualizó correctamente.'
            )

            return redirect('areas:listar_areas')

    else:
        formulario = AreaTrabajoForm(instance=area)

    return render(
        request,
        'areas/editar_area.html',
        {
            'formulario': formulario,
            'area': area
        }
    )



@login_required
def desactivar_area(request, area_id):

    verificar_director_general(request.user)

    area = get_object_or_404(AreaTrabajo, id=area_id)

    if request.method == 'POST':

        # 1. Verificar usuarios activos
        usuarios_activos = area.usuarios.filter(
            is_active=True
        )

        if usuarios_activos.exists():

            cantidad = usuarios_activos.count()

            messages.error(
                request,
                f'No se puede desactivar el área {area.nombre} '
                f'porque tiene {cantidad} usuario(s) activo(s) '
                'asignado(s). Primero debe trasladar al personal '
                'a otra área.'
            )

        else:

            # 2. Verificar solicitudes pendientes
            solicitudes_pendientes = area.solicitudes_gasto.filter(
                estado=SolicitudGasto.Estados.PENDIENTE
            )

            if solicitudes_pendientes.exists():

                cantidad = solicitudes_pendientes.count()

                messages.error(
                    request,
                    f'No se puede desactivar el área {area.nombre} '
                    f'porque tiene {cantidad} solicitud(es) '
                    'pendiente(s) de aprobación.'
                )

            else:

                # 3. Verificar solicitudes aprobadas
                # que todavía tengan dinero pendiente de desembolso
                solicitudes_aprobadas = area.solicitudes_gasto.filter(
                    estado=SolicitudGasto.Estados.APROBADA
                )

                compromisos_pendientes = []

                for solicitud in solicitudes_aprobadas:

                    if solicitud.saldo_pendiente_desembolso > 0:
                        compromisos_pendientes.append(solicitud)

                if compromisos_pendientes:

                    cantidad = len(compromisos_pendientes)

                    messages.error(
                        request,
                        f'No se puede desactivar el área {area.nombre} '
                        f'porque tiene {cantidad} solicitud(es) '
                        'aprobada(s) con dinero pendiente de desembolso.'
                    )

                else:

                    area.activa = False
                    area.save()

                    messages.success(
                        request,
                        f'El área {area.nombre} fue desactivada correctamente.'
                    )

    return redirect('areas:listar_areas')

@login_required
def reactivar_area(request, area_id):

    verificar_director_general(request.user)

    area = get_object_or_404(AreaTrabajo, id=area_id)

    if request.method == 'POST':

        area.activa = True
        area.save()

        messages.success(
            request,
            f'El área {area.nombre} fue reactivada correctamente.'
        )

    return redirect('areas:listar_areas')


@login_required
@permiso_requerido('usuarios', 'consultar')
def personal_area(request, area_id):

    usuario = request.user

    # 1. Verificar los cargos autorizados
    cargos_autorizados = [
        Usuario.Cargos.DIRECTOR_GENERAL,
        Usuario.Cargos.SUBDIRECTOR,
        Usuario.Cargos.JEFE_AREA
    ]

    if usuario.cargo not in cargos_autorizados:
        raise PermissionDenied

    # 2. Consultar el área de trabajo
    area = get_object_or_404(
        AreaTrabajo,
        id=area_id,
        activa=True
    )

    # 3. Restringir la consulta a las áreas asignadas
    if usuario.cargo != Usuario.Cargos.DIRECTOR_GENERAL:

        if not usuario.areas.filter(
            id=area.id,
            activa=True
        ).exists():
            raise PermissionDenied

       # 4. Determinar los cargos visibles según la jerarquía
    jerarquia_cargos = {
        Usuario.Cargos.DIRECTOR_GENERAL: [
            Usuario.Cargos.DIRECTOR_GENERAL,
            Usuario.Cargos.SUBDIRECTOR,
            Usuario.Cargos.JEFE_AREA,
            Usuario.Cargos.FUNCIONARIO,
            Usuario.Cargos.CONTABLE,
        ],

        Usuario.Cargos.SUBDIRECTOR: [
            Usuario.Cargos.JEFE_AREA,
            Usuario.Cargos.FUNCIONARIO,
            Usuario.Cargos.CONTABLE,
        ],

        Usuario.Cargos.JEFE_AREA: [
            Usuario.Cargos.FUNCIONARIO,
            Usuario.Cargos.CONTABLE,
        ],
    }

    cargos_visibles = [
        codigo
        for codigo in jerarquia_cargos.get(usuario.cargo, [])
        if codigo in area.cargos_permitidos
    ]

    cargos_disponibles = [
        (codigo, nombre)
        for codigo, nombre in Usuario.Cargos.choices
        if codigo in cargos_visibles
    ]

    personal_base = area.usuarios.filter(
        is_superuser=False,
        cargo__in=cargos_visibles
    )

    # 5. Calcular indicadores generales
    total_personal = personal_base.count()

    total_activos = personal_base.filter(
        is_active=True
    ).count()

    total_inactivos = personal_base.filter(
        is_active=False
    ).count()

    # 6. Calcular indicadores dinámicos por cargo
    cantidades_cargos = {
        registro['cargo']: registro['total']
        for registro in personal_base.order_by().values(
            'cargo'
        ).annotate(
            total=Count('id')
        )
    }

    indicadores_cargos = [
        {
            'codigo': codigo,
            'nombre': nombre,
            'total': cantidades_cargos.get(codigo, 0)
        }
                for codigo, nombre in cargos_disponibles
    ]

    # 7. Obtener los filtros de búsqueda
    busqueda = request.GET.get('busqueda', '').strip()
    cargo = request.GET.get('cargo', '')
    estado = request.GET.get('estado', '')

    personal = personal_base

    # 8. Buscar por nombre, apellido o usuario
    if busqueda:

        for palabra in busqueda.split():

            personal = personal.filter(
                Q(first_name__icontains=palabra) |
                Q(last_name__icontains=palabra) |
                Q(username__icontains=palabra)
            )

    # 9. Filtrar por cargo
    if cargo in cargos_visibles:

        personal = personal.filter(cargo=cargo)

    else:

        cargo = ''

    # 10. Filtrar por estado
    if estado == 'activo':

        personal = personal.filter(is_active=True)

    elif estado == 'inactivo':

        personal = personal.filter(is_active=False)

    else:

        estado = ''

    # 11. Ordenar los resultados
    personal = personal.order_by(
        'cargo',
        'first_name',
        'last_name',
        'username'
    )

    # 12. Preparar la información de la plantilla
    contexto = {
        'area': area,
        'personal': personal,

        'total_personal': total_personal,
        'total_activos': total_activos,
        'total_inactivos': total_inactivos,

        'total_jefes': cantidades_cargos.get(
            Usuario.Cargos.JEFE_AREA, 0
        ),

        'total_funcionarios': cantidades_cargos.get(
            Usuario.Cargos.FUNCIONARIO, 0
        ),

        'indicadores_cargos': indicadores_cargos,
        'total_resultados': personal.count(),

        'cargos_disponibles': cargos_disponibles,

        'busqueda': busqueda,
        'cargo_seleccionado': cargo,
        'estado_seleccionado': estado,
    }

    return render(
        request,
        'areas/personal_area.html',
        contexto
    )

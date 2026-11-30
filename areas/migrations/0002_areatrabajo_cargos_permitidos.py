
from django.db import migrations, models


def configurar_cargos_iniciales(apps, schema_editor):

    AreaTrabajo = apps.get_model('areas', 'AreaTrabajo')
    alias = schema_editor.connection.alias

    configuraciones = {
        'dirección general': [
            'DIRECTOR_GENERAL',
            'SUBDIRECTOR',
            'FUNCIONARIO',
        ],
        'producción': [
            'SUBDIRECTOR',
            'JEFE_AREA',
            'FUNCIONARIO',
        ],
        'recursos humanos': [
            'SUBDIRECTOR',
            'JEFE_AREA',
            'FUNCIONARIO',
        ],
        'contabilidad': [
            'SUBDIRECTOR',
            'JEFE_AREA',
            'FUNCIONARIO',
            'CONTABLE',
        ],
        'aseo y mantenimiento': [
            'SUBDIRECTOR',
            'JEFE_AREA',
            'FUNCIONARIO',
        ],
    }

    for area in AreaTrabajo.objects.using(alias).all():

        nombre = area.nombre.strip().casefold()

        cargos = configuraciones.get(
            nombre,
            [
                'SUBDIRECTOR',
                'JEFE_AREA',
                'FUNCIONARIO',
            ]
        )

        cargos_actuales = list(
            area.usuarios.using(alias)
            .values_list('cargo', flat=True)
            .distinct()
        )

        area.cargos_permitidos = list(
            dict.fromkeys(cargos + cargos_actuales)
        )

        area.save(
            using=alias,
            update_fields=['cargos_permitidos']
        )


class Migration(migrations.Migration):

    dependencies = [
        ('areas', '0001_initial'),
        ('usuarios', '0005_historialcargo'),
    ]

    operations = [
        migrations.AddField(
            model_name='areatrabajo',
            name='cargos_permitidos',
            field=models.JSONField(
                blank=True,
                default=list,
                help_text='Cargos que pueden estar asignados a esta área.',
                verbose_name='Cargos permitidos'
            ),
        ),

        migrations.RunPython(
            configurar_cargos_iniciales,
            migrations.RunPython.noop
        ),
    ]

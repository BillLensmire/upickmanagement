from django.db import migrations


def create_sop_table_if_missing(apps, schema_editor):
    table_name = 'sops_standardoperationprocedure'
    connection = schema_editor.connection
    if table_name in connection.introspection.table_names():
        return

    StandardOperationProcedure = apps.get_model('sops', 'StandardOperationProcedure')
    schema_editor.create_model(StandardOperationProcedure)


def noop_reverse(apps, schema_editor):
    """No-op reverse migration to avoid accidentally dropping user data."""
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('sops', '0003_sgopphase_sgopmineralapplication_sgopstep_and_more'),
    ]

    operations = [
        migrations.RunPython(create_sop_table_if_missing, noop_reverse),
    ]

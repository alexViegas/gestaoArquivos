import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
from django.db.models.functions import Upper


def padronizar_tipo_contrato(apps, schema_editor):
    """O campo era texto livre: 'e'/'t' digitados em minúsculas viram 'E'/'T'."""
    Contrato = apps.get_model("localizador", "Contrato")
    Contrato.objects.using(schema_editor.connection.alias).filter(
        tipo_contrato__in=["e", "t"]
    ).update(tipo_contrato=Upper("tipo_contrato"))


class Migration(migrations.Migration):

    dependencies = [
        ("localizador", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="aluno_arquivo",
            name="usuario",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="alunos", to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AlterField(
            model_name="profissional_arquivo",
            name="usuario",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="profissionais", to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RenameField(
            model_name="contrato",
            old_name="Id_numero_contrato",
            new_name="id_numero_contrato",
        ),
        migrations.AlterField(
            model_name="contrato",
            name="dt_final",
            field=models.DateField(blank=True, null=True),
        ),
        migrations.RunPython(padronizar_tipo_contrato, migrations.RunPython.noop),
    ]

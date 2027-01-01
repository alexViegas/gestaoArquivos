from django.db import migrations, models

# model -> app que passou a ser o dono dele
NOVO_APP = {
    "aluno_arquivo": "estudantes",
    "contato": "estudantes",
    "pendencia": "estudantes",
    "profissional_arquivo": "profissionais",
    "contrato": "profissionais",
    "documentovinculado": "documentos",
}


def mover_content_types(apps, schema_editor, desfazer=False):
    """
    Os documentos anexados, as permissões e o histórico do admin apontam para o
    ContentType. Trocar o app no registro existente preserva todos esses vínculos.
    """
    alias = schema_editor.connection.alias
    ContentType = apps.get_model("contenttypes", "ContentType")
    tipos = ContentType.objects.using(alias)

    for modelo, novo_app in NOVO_APP.items():
        origem, destino = "localizador", novo_app
        if desfazer:
            origem, destino = destino, origem
        antigo = tipos.filter(app_label=origem, model=modelo).first()
        if antigo is None:
            continue  # banco novo: o Django cria o ContentType já no app certo
        # Só existe se um "migrate" anterior parou no meio; ainda não tem vínculos.
        tipos.filter(app_label=destino, model=modelo).delete()
        antigo.app_label = destino
        antigo.save(using=alias)


def voltar_content_types(apps, schema_editor):
    mover_content_types(apps, schema_editor, desfazer=True)


class Migration(migrations.Migration):

    dependencies = [
        ("contenttypes", "0002_remove_content_type_name"),
        ("localizador", "0002_regras_de_contrato_e_usuario"),
        ("estudantes", "0001_initial"),
        ("profissionais", "0001_initial"),
        ("documentos", "0001_initial"),
    ]

    operations = [
        # As tabelas agora pertencem aos apps novos: sai só do estado, nada é apagado.
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.DeleteModel(name="Contato"),
                migrations.DeleteModel(name="Pendencia"),
                migrations.DeleteModel(name="Aluno_Arquivo"),
                migrations.DeleteModel(name="Contrato"),
                migrations.DeleteModel(name="Profissional_Arquivo"),
                migrations.DeleteModel(name="DocumentoVinculado"),
            ],
        ),
        migrations.RunPython(mover_content_types, voltar_content_types),
        migrations.AlterModelOptions(
            name="numeropassivodisponivel",
            options={
                "ordering": ["numero"],
                "verbose_name": "número passivo disponível",
                "verbose_name_plural": "números passivos disponíveis",
            },
        ),
        migrations.AlterModelOptions(
            name="usuario",
            options={"verbose_name": "usuário", "verbose_name_plural": "usuários"},
        ),
        migrations.AlterField(
            model_name="usuario",
            name="cpf_usuario",
            field=models.CharField(max_length=14, unique=True, verbose_name="CPF"),
        ),
        migrations.AlterField(
            model_name="usuario",
            name="status_usuario",
            field=models.CharField(
                choices=[("A", "Ativo"), ("I", "Inativo")],
                default="A",
                help_text="Usuários inativos não conseguem entrar no sistema.",
                max_length=1,
                verbose_name="situação",
            ),
        ),
    ]

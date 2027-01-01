from django.contrib.contenttypes.models import ContentType
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

from documentos.models import DocumentoVinculado
from estudantes.models import Aluno_Arquivo
from profissionais.models import Contrato


class MigracaoDeBancoAntigoTests(TransactionTestCase):
    """Um banco da versão com app único chega à versão atual sem perder nada."""

    def migrar(self, *alvos):
        executor = MigrationExecutor(connection)
        executor.migrate(list(alvos))
        return MigrationExecutor(connection).loader.project_state(list(alvos)).apps

    def tearDown(self):
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())

    def test_dados_e_vinculos_sao_preservados(self):
        antigo = self.migrar(("localizador", "0001_initial"))
        Tipo = antigo.get_model("contenttypes", "ContentType")
        usuario = antigo.get_model("localizador", "Usuario").objects.create(
            username="u", cpf_usuario="1")
        aluno = antigo.get_model("localizador", "Aluno_Arquivo").objects.create(
            usuario=usuario, status_arquivo_aluno="A", cod_sistema=5, nome_aluno="Ana",
            localizacao_arquivo=7)
        prof = antigo.get_model("localizador", "Profissional_Arquivo").objects.create(
            usuario=usuario, nome_profissional="Rui", cpf="2", status_arquivo_profissional="A")
        contrato = antigo.get_model("localizador", "Contrato").objects.create(
            profissional_arquivo=prof, matricula=1, funcao="Prof", dt_inicial="2020-01-01",
            dt_final="2021-01-01", tipo_contrato="e")
        Tipo.objects.filter(model="aluno_arquivo").delete()
        tipo = Tipo.objects.create(app_label="localizador", model="aluno_arquivo")
        antigo.get_model("localizador", "DocumentoVinculado").objects.create(
            nome_arquivo="rg.pdf", arquivo="aluno_arquivo/1/rg.pdf",
            content_type=tipo, object_id=aluno.pk)

        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())
        ContentType.objects.clear_cache()

        novo = Aluno_Arquivo.objects.get(pk=aluno.pk)
        self.assertEqual((novo.nome_aluno, novo.localizacao_arquivo), ("Ana", 7))
        self.assertEqual(Contrato.objects.get(pk=contrato.pk).tipo_contrato, "E")
        self.assertEqual(DocumentoVinculado.objects.get().content_object, novo)
        self.assertEqual(novo.documentos.count(), 1)

import os
import shutil
import tempfile

from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from documentos.models import DocumentoVinculado
from estudantes.forms import AlunoArquivoForm
from estudantes.models import Aluno_Arquivo
from profissionais.forms import ContratoForm
from profissionais.models import Contrato, Profissional_Arquivo

from .models import NumeroPassivoDisponivel, Usuario
from .perfis import ADMINISTRADOR
from .services.passive_numbers import liberar_numero_passivo, listar_numeros_disponiveis


def criar_usuario(username="tester", cpf="000.000.000-00", perfil=ADMINISTRADOR):
    usuario = Usuario.objects.create_user(
        username=username,
        password="senha-segura-123",
        email=f"{username}@example.com",
        cpf_usuario=cpf,
    )
    if perfil:
        usuario.groups.add(Group.objects.get(name=perfil))
    return usuario


def criar_aluno(usuario, cod_sistema, **extra):
    dados = dict(
        usuario=usuario,
        status_arquivo_aluno="A",
        cod_sistema=cod_sistema,
        nome_aluno=f"Aluno {cod_sistema}",
        cpf="111.111.111-11",
    )
    dados.update(extra)
    return Aluno_Arquivo.objects.create(**dados)


class NumeroPassivoUtilsTests(TestCase):
    def setUp(self):
        self.usuario = criar_usuario()

    def test_get_numeros_disponiveis_retorna_proximo_quando_nao_ha_livres(self):
        criar_aluno(self.usuario, 1, localizacao_arquivo=1)
        self.assertEqual(listar_numeros_disponiveis("A"), [2])

    def test_release_numero_passivo_e_idempotente(self):
        liberar_numero_passivo(10, "A")
        liberar_numero_passivo(10, "A")
        self.assertEqual(
            NumeroPassivoDisponivel.objects.filter(numero=10, tipo="A").count(), 1
        )


class LocalizacaoArquivoTests(TestCase):
    def setUp(self):
        self.usuario = criar_usuario()

    def test_numeros_automaticos_sao_sequenciais(self):
        a1 = criar_aluno(self.usuario, 1)
        a2 = criar_aluno(self.usuario, 2)
        self.assertEqual((a1.localizacao_arquivo, a2.localizacao_arquivo), (1, 2))

    def test_numero_liberado_na_exclusao_e_reaproveitado(self):
        criar_aluno(self.usuario, 1)
        a2 = criar_aluno(self.usuario, 2)
        criar_aluno(self.usuario, 3)

        a2.delete()
        self.assertTrue(NumeroPassivoDisponivel.objects.filter(numero=2, tipo="A").exists())

        novo = criar_aluno(self.usuario, 4)
        self.assertEqual(novo.localizacao_arquivo, 2)
        self.assertFalse(NumeroPassivoDisponivel.objects.filter(numero=2, tipo="A").exists())

    def test_editar_sem_mudar_numero_mantem_localizacao(self):
        aluno = criar_aluno(self.usuario, 1)
        aluno.nome_aluno = "Outro Nome"
        aluno.save()
        aluno.refresh_from_db()
        self.assertEqual(aluno.localizacao_arquivo, 1)
        self.assertEqual(NumeroPassivoDisponivel.objects.count(), 0)

    def test_trocar_numero_libera_o_antigo(self):
        a1 = criar_aluno(self.usuario, 1)
        a2 = criar_aluno(self.usuario, 2)
        a2.delete()  # libera o 2

        a1.localizacao_arquivo = 2
        a1.save()

        self.assertTrue(NumeroPassivoDisponivel.objects.filter(numero=1, tipo="A").exists())
        self.assertFalse(NumeroPassivoDisponivel.objects.filter(numero=2, tipo="A").exists())

    def test_formulario_de_edicao_oferece_o_numero_atual(self):
        aluno = criar_aluno(self.usuario, 1)
        form = AlunoArquivoForm(instance=aluno)
        valores = [valor for valor, _ in form.fields["localizacao_arquivo"].choices]
        self.assertIn(aluno.localizacao_arquivo, valores)

    def test_numeros_de_alunos_e_profissionais_sao_independentes(self):
        aluno = criar_aluno(self.usuario, 1)
        prof = Profissional_Arquivo.objects.create(
            usuario=self.usuario,
            nome_profissional="Maria Silva",
            cpf="333.333.333-33",
            status_arquivo_profissional="A",
        )
        self.assertEqual(aluno.localizacao_arquivo, 1)
        self.assertEqual(prof.localizacao_arquivo, 1)


class ProfissionalArquivoModelTests(TestCase):
    def setUp(self):
        self.usuario = criar_usuario("tester-prof", "222.222.222-22")

    def test_str_retorna_nome_profissional(self):
        profissional = Profissional_Arquivo.objects.create(
            usuario=self.usuario,
            nome_profissional="Maria Silva",
            cpf="333.333.333-33",
            status_arquivo_profissional="A",
            localizacao_arquivo=30,
            observacoes="",
        )
        self.assertEqual(str(profissional), "Maria Silva")


class ContratoFormTests(TestCase):
    def test_data_final_anterior_a_inicial_e_invalida(self):
        form = ContratoForm(data={
            "matricula": 1, "funcao": "Professor", "tipo_contrato": "E",
            "dt_inicial": "2024-05-01", "dt_final": "2024-01-01",
        })
        self.assertFalse(form.is_valid())
        self.assertIn("dt_final", form.errors)

    def test_datas_validas(self):
        form = ContratoForm(data={
            "matricula": 1, "funcao": "Professor", "tipo_contrato": "E",
            "dt_inicial": "2024-01-01", "dt_final": "2024-05-01",
        })
        self.assertTrue(form.is_valid(), form.errors)


class AcessoTests(TestCase):
    def test_paginas_exigem_login(self):
        resposta = self.client.get("/estudante/painel/")
        self.assertRedirects(resposta, "/login/?next=/estudante/painel/")

    def test_health_check_e_publico(self):
        resposta = self.client.get(reverse("health_check"))
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["status"], "healthy")

    def test_raiz_redireciona_para_login(self):
        resposta = self.client.get("/")
        self.assertRedirects(resposta, "/login/")


class PaginasTests(TestCase):
    """Garante que todas as telas principais renderizam (templates e URLs corretos)."""

    def setUp(self):
        self.usuario = criar_usuario("paginas", "555.000.000-00")
        self.client.force_login(self.usuario)
        self.aluno = criar_aluno(self.usuario, 1)
        self.prof = Profissional_Arquivo.objects.create(
            usuario=self.usuario, nome_profissional="Servidor Teste", cpf="777.777.777-77",
            status_arquivo_profissional="A",
        )

    def test_telas_de_estudante(self):
        aluno_id = self.aluno.pk
        nomes = [
            ("select_category", {}),
            ("student_dashboard", {}),
            ("student_file_location", {}),
            ("student_contacts", {}),
            ("student_pendencies", {}),
            ("student_personal_data_maintenance_list", {}),
            ("student_personal_data_create", {}),
            ("student_personal_data_edit", {"aluno_id": aluno_id}),
            ("student_personal_data_delete", {"aluno_id": aluno_id}),
            ("student_contacts_maintenance_list", {"aluno_id": aluno_id}),
            ("student_contacts_create", {"aluno_id": aluno_id}),
            ("student_pendencies_maintenance_list", {"aluno_id": aluno_id}),
            ("student_pendencies_create", {"aluno_id": aluno_id}),
            ("consultar_documentos", {}),
        ]
        for nome, kwargs in nomes:
            with self.subTest(tela=nome):
                self.assertEqual(self.client.get(reverse(nome, kwargs=kwargs)).status_code, 200)

    def test_telas_de_profissional(self):
        prof_id = self.prof.pk
        nomes = [
            ("professional_dashboard", {}),
            ("professional_file_location", {}),
            ("professional_contracts", {}),
            ("professional_personal_data_maintenance_list", {}),
            ("professional_personal_data_create", {}),
            ("professional_personal_data_edit", {"profissional_id": prof_id}),
            ("professional_personal_data_delete", {"profissional_id": prof_id}),
            ("professional_contracts_maintenance_list", {"profissional_id": prof_id}),
            ("professional_contracts_create", {"profissional_id": prof_id}),
        ]
        for nome, kwargs in nomes:
            with self.subTest(tela=nome):
                self.assertEqual(self.client.get(reverse(nome, kwargs=kwargs)).status_code, 200)


class FluxoAlunoTests(TestCase):
    def setUp(self):
        self.usuario = criar_usuario("fluxo", "666.000.000-00")
        self.client.force_login(self.usuario)

    def _dados_aluno(self, **extra):
        dados = {
            "save_aluno": "1",
            "status_arquivo_aluno": "A",
            "cod_sistema": "10",
            "nome_aluno": "Fulano de Tal",
            "cpf": "12345678901",
            "localizacao_arquivo": "",
        }
        dados.update(extra)
        return dados

    def test_cadastro_gera_numero_normaliza_cpf_e_redireciona_para_capa(self):
        resposta = self.client.post(reverse("student_personal_data_create"), self._dados_aluno())

        aluno = Aluno_Arquivo.objects.get(cod_sistema=10)
        self.assertRedirects(
            resposta,
            reverse("generate_student_cover", kwargs={"aluno_id": aluno.pk}),
            fetch_redirect_response=False,
        )
        self.assertEqual(aluno.cpf, "123.456.789-01")
        self.assertEqual(aluno.localizacao_arquivo, 1)
        self.assertEqual(aluno.usuario, self.usuario)

    def test_edicao_preserva_localizacao(self):
        aluno = criar_aluno(self.usuario, 20)
        url = reverse("student_personal_data_edit", kwargs={"aluno_id": aluno.pk})

        # o <select> já vem com o número atual marcado
        self.assertContains(self.client.get(url), f'<option value="{aluno.localizacao_arquivo}" selected>')

        resposta = self.client.post(url, self._dados_aluno(
            cod_sistema="20", nome_aluno="Nome Alterado",
            localizacao_arquivo=str(aluno.localizacao_arquivo),
        ))
        self.assertRedirects(resposta, url)

        numero_antes = aluno.localizacao_arquivo
        aluno.refresh_from_db()
        self.assertEqual(aluno.nome_aluno, "Nome Alterado")
        self.assertEqual(aluno.localizacao_arquivo, numero_antes)

    def test_cpf_invalido_e_rejeitado(self):
        resposta = self.client.post(
            reverse("student_personal_data_create"), self._dados_aluno(cpf="123")
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(Aluno_Arquivo.objects.exists())

    def test_exclusao_libera_o_numero(self):
        aluno = criar_aluno(self.usuario, 30)
        numero = aluno.localizacao_arquivo
        self.client.post(reverse("student_personal_data_delete", kwargs={"aluno_id": aluno.pk}))
        self.assertFalse(Aluno_Arquivo.objects.filter(pk=aluno.pk).exists())
        self.assertTrue(NumeroPassivoDisponivel.objects.filter(numero=numero, tipo="A").exists())


class FluxoProfissionalTests(TestCase):
    def setUp(self):
        self.usuario = criar_usuario("fluxo-prof", "888.000.000-00")
        self.client.force_login(self.usuario)

    def test_cadastro_de_servidor_e_contrato(self):
        resposta = self.client.post(reverse("professional_personal_data_create"), {
            "save_profissional": "1",
            "nome_profissional": "Ana Souza",
            "cpf": "98765432100",
            "status_arquivo_profissional": "A",
            "localizacao_arquivo": "",
        })
        prof = Profissional_Arquivo.objects.get(nome_profissional="Ana Souza")
        self.assertRedirects(
            resposta,
            reverse("generate_professional_cover", kwargs={"profissional_id": prof.pk}),
            fetch_redirect_response=False,
        )
        self.assertEqual(prof.cpf, "987.654.321-00")
        self.assertEqual(prof.localizacao_arquivo, 1)

        resposta = self.client.post(
            reverse("professional_contracts_create", kwargs={"profissional_id": prof.pk}),
            {"matricula": "123", "funcao": "Professora", "tipo_contrato": "E",
             "dt_inicial": "2020-02-01", "dt_final": "2030-02-01"},
        )
        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(Contrato.objects.filter(profissional_arquivo=prof).count(), 1)


class CapaPdfViewsTests(TestCase):
    def setUp(self):
        self.usuario = criar_usuario("pdf-user", "444.444.444-44")
        self.client.force_login(self.usuario)

    def test_generate_student_cover_pdf_retorna_pdf(self):
        aluno = criar_aluno(self.usuario, 101, nome_aluno="Aluno PDF", localizacao_arquivo=101)
        resposta = self.client.get(f"/estudante/gerar_capa/{aluno.id_aluno_arquivo}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta["Content-Type"], "application/pdf")
        self.assertTrue(resposta.content.startswith(b"%PDF"))

    def test_generate_professional_cover_pdf_retorna_pdf_sem_contrato(self):
        profissional = Profissional_Arquivo.objects.create(
            usuario=self.usuario, nome_profissional="Servidor PDF", cpf="666.666.666-66",
            status_arquivo_profissional="A", localizacao_arquivo=202, observacoes="",
        )
        resposta = self.client.get(f"/profissional/gerar_capa/{profissional.id_profissional_arquivo}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta["Content-Type"], "application/pdf")
        self.assertTrue(resposta.content.startswith(b"%PDF"))

    def test_capa_profissional_com_contrato_e_acentos(self):
        profissional = Profissional_Arquivo.objects.create(
            usuario=self.usuario, nome_profissional="José da Conceição", cpf="123.123.123-12",
            status_arquivo_profissional="A", observacoes="Observação com acentuação – e travessão",
        )
        Contrato.objects.create(
            profissional_arquivo=profissional, matricula=1, funcao="Professora",
            dt_inicial="2000-02-01", dt_final="2030-02-01", tipo_contrato="E",
        )
        resposta = self.client.get(f"/profissional/gerar_capa/{profissional.id_profissional_arquivo}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertTrue(resposta.content.startswith(b"%PDF"))

    def test_capa_aluno_com_pendencias(self):
        aluno = criar_aluno(self.usuario, 102, nome_aluno="Aluno com Pendência")
        aluno.pendencias.create(
            dt_lancamento_pendencia="2024-03-01", tipo_pendencia="Histórico", descricao="Falta histórico",
        )
        aluno.pendencias.create(
            dt_lancamento_pendencia="2024-03-02", tipo_pendencia="RG", descricao="Falta cópia do RG",
        )
        resposta = self.client.get(f"/estudante/gerar_capa/{aluno.id_aluno_arquivo}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertTrue(resposta.content.startswith(b"%PDF"))


_MEDIA_TMP = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=_MEDIA_TMP)
class DocumentosTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(_MEDIA_TMP, ignore_errors=True)

    def setUp(self):
        self.usuario = criar_usuario("docs", "999.000.000-00")
        self.client.force_login(self.usuario)
        self.aluno = criar_aluno(self.usuario, 1)
        self.url_edicao = reverse("student_personal_data_edit", kwargs={"aluno_id": self.aluno.pk})

    def _enviar(self, nome="teste.pdf", conteudo=b"%PDF-1.4 conteudo"):
        return self.client.post(self.url_edicao, {
            "upload_documento": "1",
            "descricao": "Documento de teste",
            "arquivo": SimpleUploadedFile(nome, conteudo),
        })

    def test_upload_visualizacao_e_exclusao(self):
        resposta = self._enviar()
        self.assertRedirects(resposta, self.url_edicao)

        doc = DocumentoVinculado.objects.get()
        self.assertEqual(doc.content_object, self.aluno)
        caminho = doc.arquivo.path
        self.assertTrue(os.path.exists(caminho))

        download = self.client.get(reverse("view_documento_vinculado", kwargs={"documento_id": doc.pk}))
        self.assertEqual(download.status_code, 200)
        self.assertEqual(b"".join(download.streaming_content), b"%PDF-1.4 conteudo")
        download.close()

        self.client.post(reverse("delete_documento_vinculado", kwargs={"documento_id": doc.pk}))
        self.assertFalse(DocumentoVinculado.objects.exists())
        self.assertFalse(os.path.exists(caminho))

    def test_extensao_nao_permitida_e_rejeitada(self):
        resposta = self._enviar(nome="programa.exe", conteudo=b"MZ")
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(DocumentoVinculado.objects.exists())

    def test_documento_exige_login(self):
        self._enviar()
        doc = DocumentoVinculado.objects.get()
        self.client.logout()
        resposta = self.client.get(reverse("view_documento_vinculado", kwargs={"documento_id": doc.pk}))
        self.assertEqual(resposta.status_code, 302)

    def test_excluir_aluno_remove_documentos_e_arquivos(self):
        self._enviar()
        caminho = DocumentoVinculado.objects.get().arquivo.path
        self.client.post(reverse("student_personal_data_delete", kwargs={"aluno_id": self.aluno.pk}))
        self.assertFalse(DocumentoVinculado.objects.exists())
        self.assertFalse(os.path.exists(caminho))

    def test_consulta_de_documentos_lista_e_filtra(self):
        self._enviar()
        url = reverse("consultar_documentos")
        self.assertContains(self.client.get(url), "teste.pdf")
        self.assertNotContains(self.client.get(url, {"q": "inexistente"}), "teste.pdf")

"""Perfis, paginação, regras de contrato, usuários e fuso horário."""

import datetime

from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from documentos.models import DocumentoVinculado
from estudantes.models import Aluno_Arquivo, Contato, Pendencia
from profissionais.forms import ContratoForm
from profissionais.models import Contrato, Profissional_Arquivo

from .perfis import ADMINISTRADOR, CONSULTA, SECRETARIA
from .tests import criar_aluno, criar_usuario


class PerfisTests(TestCase):
    def setUp(self):
        self.dono = criar_usuario("dono", "000.000.000-01")
        self.aluno = criar_aluno(self.dono, 1)
        self.prof = Profissional_Arquivo.objects.create(
            usuario=self.dono, nome_profissional="Servidora", cpf="777.777.777-77",
            status_arquivo_profissional="A",
        )
        self.contato = Contato.objects.create(
            aluno_arquivo=self.aluno, telefone="65 99999-0000", pessoa_contato="Mãe")
        self.pendencia = Pendencia.objects.create(
            aluno_arquivo=self.aluno, dt_lancamento_pendencia="2026-01-01",
            tipo_pendencia="RG", descricao="Falta RG")
        self.contrato = Contrato.objects.create(
            profissional_arquivo=self.prof, matricula=1, funcao="Professora",
            dt_inicial="2020-01-01", tipo_contrato="E")
        self.doc = DocumentoVinculado.objects.create(
            nome_arquivo="a.pdf", arquivo="aluno_arquivo/1/a.pdf", content_object=self.aluno)

        a, p = {"aluno_id": self.aluno.pk}, {"profissional_id": self.prof.pk}
        self.leitura = [
            reverse(n) for n in (
                "student_dashboard", "student_file_location", "student_contacts",
                "student_pendencies", "student_personal_data_maintenance_list",
                "professional_dashboard", "professional_file_location", "professional_contracts",
                "professional_personal_data_maintenance_list", "consultar_documentos",
            )
        ] + [
            reverse("generate_student_cover", kwargs=a),
            reverse("generate_professional_cover", kwargs=p),
            reverse("student_contacts_maintenance_list", kwargs=a),
            reverse("student_pendencies_maintenance_list", kwargs=a),
            reverse("professional_contracts_maintenance_list", kwargs=p),
        ]
        self.edicao = [
            reverse("student_personal_data_create"),
            reverse("student_personal_data_edit", kwargs=a),
            reverse("student_contacts_create", kwargs=a),
            reverse("student_contacts_edit", kwargs={**a, "contato_id": self.contato.pk}),
            reverse("student_contact_delete", kwargs={**a, "contato_id": self.contato.pk}),
            reverse("student_pendencies_create", kwargs=a),
            reverse("student_pendencies_edit", kwargs={**a, "pendencia_id": self.pendencia.pk}),
            reverse("student_pendency_delete", kwargs={**a, "pendencia_id": self.pendencia.pk}),
            reverse("professional_personal_data_create"),
            reverse("professional_personal_data_edit", kwargs=p),
            reverse("professional_contracts_create", kwargs=p),
            reverse("professional_contracts_edit", kwargs={**p, "contrato_id": self.contrato.pk}),
        ]
        self.exclusao = [
            reverse("student_personal_data_delete", kwargs=a),
            reverse("professional_personal_data_delete", kwargs=p),
            reverse("professional_contract_delete", kwargs={**p, "contrato_id": self.contrato.pk}),
            reverse("delete_documento_vinculado", kwargs={"documento_id": self.doc.pk}),
        ]

    def conferir(self, perfil, edita, exclui):
        self.client.force_login(criar_usuario("alvo", "000.000.000-02", perfil=perfil))
        esperado = [(u, 200) for u in self.leitura]
        esperado += [(u, 200 if edita else 403) for u in self.edicao]
        esperado += [(u, 200 if exclui else 403) for u in self.exclusao]
        for url, status in esperado:
            with self.subTest(perfil=perfil, url=url):
                self.assertEqual(self.client.get(url).status_code, status)
                if status == 403:
                    self.assertEqual(self.client.post(url).status_code, 403)

    def test_sem_perfil_so_consulta(self):
        self.conferir(None, edita=False, exclui=False)

    def test_consulta(self):
        self.conferir(CONSULTA, edita=False, exclui=False)

    def test_secretaria(self):
        self.conferir(SECRETARIA, edita=True, exclui=False)

    def test_administrador(self):
        self.conferir(ADMINISTRADOR, edita=True, exclui=True)

    def test_anonimo_vai_para_o_login(self):
        for url in self.leitura + self.edicao + self.exclusao:
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), f"/login/?next={url}")

    def test_envio_de_documento_exige_permissao_propria(self):
        Group.objects.get(name=SECRETARIA).permissions.filter(
            codename="add_documentovinculado").first().group_set.clear()
        self.client.force_login(criar_usuario("sec", "000.000.000-03", perfil=SECRETARIA))
        resposta = self.client.post(
            reverse("student_personal_data_edit", kwargs={"aluno_id": self.aluno.pk}),
            {"upload_documento": "1", "arquivo": SimpleUploadedFile("x.pdf", b"%PDF")})
        self.assertEqual(resposta.status_code, 403)

    def test_migrate_nao_devolve_permissoes_retiradas(self):
        grupo = Group.objects.get(name=SECRETARIA)
        grupo.permissions.remove(*grupo.permissions.filter(content_type__app_label="documentos"))
        call_command("migrate", verbosity=0)
        self.assertFalse(grupo.permissions.filter(content_type__app_label="documentos").exists())

    def test_consulta_nao_ve_botoes_de_edicao(self):
        self.client.force_login(criar_usuario("con", "000.000.000-04", perfil=CONSULTA))
        resposta = self.client.get(reverse("student_personal_data_maintenance_list"))
        self.assertNotContains(resposta, "Adicionar Novo Aluno")
        self.assertNotContains(resposta, "Detalhes/Manutenção")


class ListagemTests(TestCase):
    def setUp(self):
        self.usuario = criar_usuario()
        self.client.force_login(self.usuario)
        for n in range(1, 31):
            criar_aluno(self.usuario, n, nome_aluno=f"Aluno {n:02}", cpf=None)
        criar_aluno(self.usuario, 99, nome_aluno="JOSÉ ÁVILA", cpf="123.456.789-01")
        self.url = reverse("student_file_location")

    def test_paginas(self):
        primeira = self.client.get(self.url)
        self.assertEqual(len(primeira.context["alunos"]), 25)
        self.assertContains(primeira, 'href="?page=2"')
        self.assertEqual(len(self.client.get(self.url, {"page": 2}).context["alunos"]), 6)

    def test_pagina_invalida_nao_da_erro(self):
        for valor in ("abc", "0", "999"):
            self.assertEqual(self.client.get(self.url, {"page": valor}).status_code, 200)

    def test_busca_alcanca_todas_as_paginas_e_ignora_maiusculas_acentuadas(self):
        for termo in ("josé á", "123.456", "12345678901"):
            with self.subTest(termo=termo):
                resposta = self.client.get(self.url, {"q": termo})
                self.assertEqual([a.cod_sistema for a in resposta.context["alunos"]], [99])

    def test_busca_trata_simbolos_como_texto(self):
        self.assertEqual(len(self.client.get(self.url, {"q": "(.*"}).context["alunos"]), 0)

    def test_links_de_pagina_preservam_a_busca(self):
        self.assertContains(self.client.get(self.url, {"q": "aluno"}), 'href="?q=aluno&amp;page=2"')


class ContratoTests(TestCase):
    def validar(self, **extra):
        return ContratoForm(data={
            "matricula": 1, "funcao": "Professor", "tipo_contrato": "E",
            "dt_inicial": "2024-01-01", "dt_final": "", **extra})

    def test_efetivo_sem_data_final(self):
        self.assertTrue(self.validar().is_valid())

    def test_temporario_exige_data_final(self):
        self.assertIn("dt_final", self.validar(tipo_contrato="T").errors)

    def test_tipo_fora_da_lista_e_rejeitado(self):
        self.assertIn("tipo_contrato", self.validar(tipo_contrato="X").errors)

    def test_telas_com_contrato_sem_data_final(self):
        usuario = criar_usuario()
        prof = Profissional_Arquivo.objects.create(
            usuario=usuario, nome_profissional="Ana", cpf="1", status_arquivo_profissional="A")
        Contrato.objects.create(profissional_arquivo=prof, matricula=1, funcao="Prof",
                                dt_inicial="2024-01-01", tipo_contrato="E")
        self.client.force_login(usuario)
        self.assertContains(self.client.get(reverse("professional_contracts")), "Sem data final")
        capa = reverse("generate_professional_cover", kwargs={"profissional_id": prof.pk})
        self.assertEqual(self.client.get(capa).status_code, 200)


class UsuarioTests(TestCase):
    def test_usuario_com_cadastros_nao_pode_ser_apagado(self):
        usuario = criar_usuario()
        criar_aluno(usuario, 1)
        with self.assertRaises(ProtectedError):
            usuario.delete()
        self.assertEqual(Aluno_Arquivo.objects.count(), 1)

    def test_usuario_inativo_nao_entra(self):
        usuario = criar_usuario()
        dados = {"username": "tester", "password": "senha-segura-123"}
        usuario.status_usuario = "I"
        usuario.save()
        self.assertEqual(self.client.post(reverse("login"), dados).status_code, 200)
        usuario.status_usuario = "A"
        usuario.save()
        self.assertRedirects(self.client.post(reverse("login"), dados), reverse("select_category"))

    def test_cadastro_de_usuario_no_admin_com_perfil(self):
        admin = criar_usuario("chefe", "000.000.000-09")
        admin.is_staff = admin.is_superuser = True
        admin.save()
        self.client.force_login(admin)
        grupo = Group.objects.get(name=SECRETARIA)
        resposta = self.client.post(reverse("admin:localizador_usuario_add"), {
            "username": "nova", "email": "", "cpf_usuario": "1", "groups": [grupo.pk],
            "password1": "uma-senha-boa-9", "password2": "uma-senha-boa-9",
        })
        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(list(grupo.user_set.values_list("username", flat=True)), ["nova"])


class FusoHorarioTests(TestCase):
    def test_horario_de_mato_grosso(self):
        meio_dia_utc = datetime.datetime(2026, 7, 1, 12, tzinfo=datetime.timezone.utc)
        self.assertEqual(timezone.localtime(meio_dia_utc).hour, 8)

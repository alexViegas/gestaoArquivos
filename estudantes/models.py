from django.conf import settings
from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from django.db.models.signals import pre_delete
from django.dispatch import receiver

from localizador.models import LocalizacaoArquivoMixin
from localizador.services.passive_numbers import liberar_numero_passivo

# As tabelas mantêm o prefixo "localizador_" de quando havia um app só:
# assim a divisão não precisou mover nenhum dado.


class Aluno_Arquivo(LocalizacaoArquivoMixin):
    TIPO_NUMERO = 'A'

    id_aluno_arquivo = models.AutoField(primary_key=True)

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="alunos"
    )

    status_arquivo_aluno = models.CharField(
        max_length=1,
        choices=[('A', 'Ativo'), ('P', 'Permanente')]
    )

    cod_sistema = models.IntegerField(unique=True)
    nome_aluno = models.CharField(max_length=100)
    cpf = models.CharField(max_length=14, blank=True, null=True)

    localizacao_arquivo = models.IntegerField(
        unique=True,
        null=True,
        blank=True
    )

    # Relação reversa (sem coluna no banco): permite .documentos.all(),
    # filter(documentos__isnull=False), prefetch_related('documentos') e
    # exclusão em cascata dos documentos ao apagar o aluno.
    documentos = GenericRelation('documentos.DocumentoVinculado')

    class Meta:
        db_table = "localizador_aluno_arquivo"
        verbose_name = "aluno"
        verbose_name_plural = "alunos"

    def __str__(self):
        return self.nome_aluno


@receiver(pre_delete, sender=Aluno_Arquivo)
def aluno_arquivo_pre_delete(sender, instance, **kwargs):
    if instance.localizacao_arquivo:
        liberar_numero_passivo(instance.localizacao_arquivo, 'A')


class Contato(models.Model):
    id_contato = models.AutoField(primary_key=True)

    aluno_arquivo = models.ForeignKey(
        Aluno_Arquivo,
        on_delete=models.CASCADE,
        related_name="contatos"
    )

    telefone = models.CharField(max_length=20)
    pessoa_contato = models.CharField(max_length=100)

    class Meta:
        db_table = "localizador_contato"

    def __str__(self):
        return f"Contato para {self.aluno_arquivo.nome_aluno}: {self.pessoa_contato}"


class Pendencia(models.Model):
    id_pendencia = models.AutoField(primary_key=True)

    aluno_arquivo = models.ForeignKey(
        Aluno_Arquivo,
        on_delete=models.CASCADE,
        related_name="pendencias"
    )

    dt_lancamento_pendencia = models.DateField()
    tipo_pendencia = models.CharField(max_length=50)
    descricao = models.CharField(max_length=200)

    class Meta:
        db_table = "localizador_pendencia"
        verbose_name = "pendência"
        verbose_name_plural = "pendências"

    def __str__(self):
        return f"Pendência para {self.aluno_arquivo.nome_aluno}: {self.tipo_pendencia}"

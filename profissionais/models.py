from django.conf import settings
from django.contrib.contenttypes.fields import GenericRelation
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.signals import pre_delete
from django.dispatch import receiver

from localizador.models import LocalizacaoArquivoMixin
from localizador.services.passive_numbers import liberar_numero_passivo

# As tabelas mantêm o prefixo "localizador_" de quando havia um app só:
# assim a divisão não precisou mover nenhum dado.


class Profissional_Arquivo(LocalizacaoArquivoMixin):
    TIPO_NUMERO = 'P'

    id_profissional_arquivo = models.AutoField(primary_key=True)

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="profissionais"
    )

    nome_profissional = models.CharField(max_length=100)
    cpf = models.CharField(max_length=14, unique=True)

    status_arquivo_profissional = models.CharField(
        max_length=1,
        choices=[('A', 'Ativo'), ('P', 'Permanente')]
    )

    localizacao_arquivo = models.IntegerField(
        unique=True,
        null=True,
        blank=True
    )

    observacoes = models.TextField("observações", blank=True, null=True)

    documentos = GenericRelation('documentos.DocumentoVinculado')

    class Meta:
        db_table = "localizador_profissional_arquivo"
        verbose_name = "servidor"
        verbose_name_plural = "servidores"

    def __str__(self):
        return self.nome_profissional


@receiver(pre_delete, sender=Profissional_Arquivo)
def profissional_arquivo_pre_delete(sender, instance, **kwargs):
    if instance.localizacao_arquivo:
        liberar_numero_passivo(instance.localizacao_arquivo, 'P')


class Contrato(models.Model):
    class Tipo(models.TextChoices):
        EFETIVO = 'E', 'Efetivo'
        TEMPORARIO = 'T', 'Temporário'

    id_numero_contrato = models.AutoField(primary_key=True)

    profissional_arquivo = models.ForeignKey(
        Profissional_Arquivo,
        on_delete=models.CASCADE,
        related_name="contratos"
    )

    matricula = models.IntegerField("matrícula")
    funcao = models.CharField("função", max_length=50)
    tipo_contrato = models.CharField("tipo de contrato", max_length=1, choices=Tipo.choices)
    dt_inicial = models.DateField("data inicial")
    dt_final = models.DateField(
        "data final", null=True, blank=True,
        help_text="Obrigatória apenas para contrato temporário.",
    )

    class Meta:
        db_table = "localizador_contrato"

    def __str__(self):
        return f"Contrato {self.id_numero_contrato} para {self.profissional_arquivo.nome_profissional}"

    def clean(self):
        super().clean()
        if self.tipo_contrato == self.Tipo.TEMPORARIO and not self.dt_final:
            raise ValidationError({"dt_final": "Informe a data final do contrato temporário."})
        if self.dt_inicial and self.dt_final and self.dt_final < self.dt_inicial:
            raise ValidationError(
                {"dt_final": "A data final não pode ser anterior à data inicial."}
            )

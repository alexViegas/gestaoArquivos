"""Base comum do sistema: usuários e numeração dos arquivos passivos."""

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models, transaction

from .services.passive_numbers import (
    liberar_numero_passivo,
    listar_numeros_disponiveis,
    reservar_numero_passivo,
)


class Usuario(AbstractUser):
    cpf_usuario = models.CharField("CPF", max_length=14, unique=True)

    status_usuario = models.CharField(
        "situação",
        max_length=1,
        choices=[
            ('A', 'Ativo'),
            ('I', 'Inativo')
        ],
        default='A',
        help_text="Usuários inativos não conseguem entrar no sistema.",
    )

    USERNAME_FIELD = 'username'
    # cpf_usuario é único e obrigatório: precisa ser pedido no createsuperuser,
    # senão o segundo superusuário criado colidiria com o CPF vazio do primeiro.
    REQUIRED_FIELDS = ['email', 'cpf_usuario']

    class Meta(AbstractUser.Meta):
        verbose_name = "usuário"
        verbose_name_plural = "usuários"

    def __str__(self):
        return self.username


class NumeroPassivoDisponivel(models.Model):

    TIPO_CHOICES = (
        ('A', 'Aluno'),
        ('P', 'Profissional'),
    )

    id = models.AutoField(primary_key=True)
    numero = models.IntegerField()
    tipo = models.CharField(max_length=1, choices=TIPO_CHOICES)

    class Meta:
        ordering = ["numero"]
        unique_together = ('numero', 'tipo')
        verbose_name = "número passivo disponível"
        verbose_name_plural = "números passivos disponíveis"

    def __str__(self):
        return f"{self.numero} - {self.get_tipo_display()}"


class LocalizacaoArquivoMixin(models.Model):
    """
    Comportamento comum de Aluno_Arquivo e Profissional_Arquivo para o campo
    ``localizacao_arquivo`` (número da caixa/pasta do arquivo passivo).

    Regras:
    - sem número informado: reaproveita um número liberado ou usa o próximo sequencial;
    - número informado: precisa estar disponível (ou ser o próprio número atual);
    - ao trocar de número, o antigo volta para a lista de disponíveis;
    - ao excluir o registro, o número volta para a lista de disponíveis.

    Classe abstrata sem campos: não altera o esquema do banco (sem migração).
    """

    TIPO_NUMERO = None  # 'A' (aluno) ou 'P' (profissional), definido nas subclasses

    class Meta:
        abstract = True

    def _localizacao_no_banco(self):
        if not self.pk:
            return None
        return (
            type(self).objects.filter(pk=self.pk)
            .values_list('localizacao_arquivo', flat=True)
            .first()
        )

    def clean(self):
        super().clean()
        if self.localizacao_arquivo:
            validos = set(listar_numeros_disponiveis(self.TIPO_NUMERO))
            atual = self._localizacao_no_banco()
            if atual:
                validos.add(atual)  # manter o próprio número é sempre permitido
            if self.localizacao_arquivo not in validos:
                raise ValidationError({
                    "localizacao_arquivo":
                        "Número inválido. Use apenas número disponível ou o próximo sequencial."
                })

    def save(self, *args, **kwargs):
        tipo = self.TIPO_NUMERO
        with transaction.atomic():
            antigo = self._localizacao_no_banco()

            if not self.localizacao_arquivo:
                # mantém o número que já tinha; se não tinha, reserva um novo
                self.localizacao_arquivo = antigo or reservar_numero_passivo(tipo)
            else:
                NumeroPassivoDisponivel.objects.filter(
                    numero=self.localizacao_arquivo,
                    tipo=tipo,
                ).delete()

            if antigo and antigo != self.localizacao_arquivo:
                liberar_numero_passivo(antigo, tipo)

            super().save(*args, **kwargs)


def get_upload_path(instance, filename):
    # Referenciada pela migração 0001: não renomear nem mover.
    return f"{instance.content_type.model}/{instance.object_id}/{filename}"

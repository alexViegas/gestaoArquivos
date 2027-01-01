import os
import re

from django import forms
from django.core.exceptions import ValidationError

from .models import (
    Aluno_Arquivo,
    Contato,
    Contrato,
    DocumentoVinculado,
    Pendencia,
    Profissional_Arquivo,
    Usuario,
)
from .utils import get_numeros_disponiveis

# Formato ISO é o único aceito por <input type="date">; sem isso, com a língua pt-br,
# a data vinha como dd/mm/aaaa e o campo aparecia vazio ao editar.
FORMATO_DATA_HTML = "%Y-%m-%d"


def _widget_data():
    return forms.DateInput(format=FORMATO_DATA_HTML, attrs={"type": "date"})


def normalizar_cpf(valor):
    """Aceita '12345678901' ou '123.456.789-01' e devolve sempre '123.456.789-01'."""
    if not valor:
        return valor
    digitos = re.sub(r"\D", "", valor)
    if len(digitos) != 11:
        raise ValidationError("Informe um CPF com 11 dígitos.")
    return f"{digitos[:3]}.{digitos[3:6]}.{digitos[6:9]}-{digitos[9:]}"


class UsuarioForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(), label="Senha")

    class Meta:
        model = Usuario
        fields = ["username", "first_name", "email", "cpf_usuario", "status_usuario", "password"]

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.set_password(self.cleaned_data["password"])  # nunca gravar senha em texto puro
        if commit:
            usuario.save()
        return usuario


class LocalizacaoArquivoFormMixin:
    """
    Transforma ``localizacao_arquivo`` em uma lista com os números disponíveis.

    Ao editar, o número atual do registro também é oferecido (e vem selecionado);
    antes ele não aparecia na lista e a edição trocava o número silenciosamente.
    Ao criar, a opção em branco significa "próximo disponível".
    """

    tipo_numero = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        atual = self.instance.localizacao_arquivo if self.instance.pk else None
        numeros = set(get_numeros_disponiveis(self.tipo_numero))
        if atual:
            numeros.add(atual)

        opcoes = [(numero, str(numero)) for numero in sorted(numeros)]
        if not atual:
            opcoes.insert(0, ("", "Automático (próximo disponível)"))

        self.fields["localizacao_arquivo"] = forms.TypedChoiceField(
            label="Localização do arquivo",
            choices=opcoes,
            coerce=int,
            empty_value=None,
            required=bool(atual),
        )


class ProfissionalArquivoForm(LocalizacaoArquivoFormMixin, forms.ModelForm):
    tipo_numero = "P"

    class Meta:
        model = Profissional_Arquivo
        fields = ["nome_profissional", "cpf", "status_arquivo_profissional", "localizacao_arquivo"]

    def clean_cpf(self):
        return normalizar_cpf(self.cleaned_data.get("cpf"))


class AlunoArquivoForm(LocalizacaoArquivoFormMixin, forms.ModelForm):
    tipo_numero = "A"

    class Meta:
        model = Aluno_Arquivo
        # "usuario" é definido automaticamente na view (usuário logado)
        fields = ["status_arquivo_aluno", "cod_sistema", "nome_aluno", "cpf", "localizacao_arquivo"]

    def clean_cpf(self):
        return normalizar_cpf(self.cleaned_data.get("cpf"))


class ContratoForm(forms.ModelForm):
    class Meta:
        model = Contrato
        fields = ["matricula", "funcao", "dt_inicial", "dt_final", "tipo_contrato"]
        widgets = {
            "dt_inicial": _widget_data(),
            "dt_final": _widget_data(),
        }

    def clean(self):
        dados = super().clean()
        inicio = dados.get("dt_inicial")
        fim = dados.get("dt_final")
        if inicio and fim and fim < inicio:
            self.add_error("dt_final", "A data final não pode ser anterior à data inicial.")
        return dados


class ContatoForm(forms.ModelForm):
    class Meta:
        model = Contato
        fields = ["telefone", "pessoa_contato"]


class PendenciaForm(forms.ModelForm):
    class Meta:
        model = Pendencia
        fields = ["dt_lancamento_pendencia", "tipo_pendencia", "descricao"]
        widgets = {
            "dt_lancamento_pendencia": _widget_data(),
        }


EXTENSOES_PERMITIDAS = {"pdf", "jpg", "jpeg", "png", "doc", "docx", "xls", "xlsx", "odt", "ods", "txt"}
TAMANHO_MAXIMO_MB = 10


class DocumentoVinculadoForm(forms.ModelForm):
    class Meta:
        model = DocumentoVinculado
        fields = ["arquivo", "descricao"]
        widgets = {
            "descricao": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["arquivo"].required = True
        self.fields["descricao"].label = "Descrição (Opcional)"

    def clean_arquivo(self):
        arquivo = self.cleaned_data["arquivo"]
        extensao = os.path.splitext(arquivo.name)[1].lower().lstrip(".")
        if extensao not in EXTENSOES_PERMITIDAS:
            raise ValidationError(
                "Tipo de arquivo não permitido. Use: " + ", ".join(sorted(EXTENSOES_PERMITIDAS)) + "."
            )
        if arquivo.size > TAMANHO_MAXIMO_MB * 1024 * 1024:
            raise ValidationError(f"O arquivo excede o limite de {TAMANHO_MAXIMO_MB} MB.")
        return arquivo

from django import forms

from localizador.forms import LocalizacaoArquivoFormMixin, normalizar_cpf, widget_data

from .models import Aluno_Arquivo, Contato, Pendencia


class AlunoArquivoForm(LocalizacaoArquivoFormMixin, forms.ModelForm):
    tipo_numero = "A"

    class Meta:
        model = Aluno_Arquivo
        # "usuario" é definido automaticamente na view (usuário logado)
        fields = ["status_arquivo_aluno", "cod_sistema", "nome_aluno", "cpf", "localizacao_arquivo"]

    def clean_cpf(self):
        return normalizar_cpf(self.cleaned_data.get("cpf"))


class ContatoForm(forms.ModelForm):
    class Meta:
        model = Contato
        fields = ["telefone", "pessoa_contato"]


class PendenciaForm(forms.ModelForm):
    class Meta:
        model = Pendencia
        fields = ["dt_lancamento_pendencia", "tipo_pendencia", "descricao"]
        widgets = {
            "dt_lancamento_pendencia": widget_data(),
        }

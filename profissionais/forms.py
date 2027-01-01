from django import forms

from localizador.forms import LocalizacaoArquivoFormMixin, normalizar_cpf, widget_data

from .models import Contrato, Profissional_Arquivo


class ProfissionalArquivoForm(LocalizacaoArquivoFormMixin, forms.ModelForm):
    tipo_numero = "P"

    class Meta:
        model = Profissional_Arquivo
        fields = ["nome_profissional", "cpf", "status_arquivo_profissional", "localizacao_arquivo", "observacoes"]
        widgets = {"observacoes": forms.Textarea(attrs={"rows": 3})}

    def clean_cpf(self):
        return normalizar_cpf(self.cleaned_data.get("cpf"))


class ContratoForm(forms.ModelForm):
    class Meta:
        model = Contrato
        fields = ["matricula", "funcao", "tipo_contrato", "dt_inicial", "dt_final"]
        widgets = {
            "dt_inicial": widget_data(),
            "dt_final": widget_data(),
        }

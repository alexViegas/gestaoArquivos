import os

from django import forms
from django.core.exceptions import ValidationError

from .models import DocumentoVinculado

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

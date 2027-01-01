"""Peças de formulário compartilhadas pelos apps."""

import re

from django import forms
from django.core.exceptions import ValidationError

from .services.passive_numbers import listar_numeros_disponiveis

# Formato ISO é o único aceito por <input type="date">; sem isso, com a língua pt-br,
# a data vinha como dd/mm/aaaa e o campo aparecia vazio ao editar.
FORMATO_DATA_HTML = "%Y-%m-%d"


def widget_data():
    return forms.DateInput(format=FORMATO_DATA_HTML, attrs={"type": "date"})


def normalizar_cpf(valor):
    """Aceita '12345678901' ou '123.456.789-01' e devolve sempre '123.456.789-01'."""
    if not valor:
        return valor
    digitos = re.sub(r"\D", "", valor)
    if len(digitos) != 11:
        raise ValidationError("Informe um CPF com 11 dígitos.")
    return f"{digitos[:3]}.{digitos[3:6]}.{digitos[6:9]}-{digitos[9:]}"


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
        numeros = set(listar_numeros_disponiveis(self.tipo_numero))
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

"""
Atalhos de compatibilidade.

A regra de negócio da numeração de arquivos passivos vive em
``localizador.services.passive_numbers`` (única implementação, com
``select_for_update``). Este módulo apenas mantém os nomes antigos para que
models, forms e testes existentes continuem funcionando.
"""

from .services.passive_numbers import (
    listar_numeros_disponiveis as get_numeros_disponiveis,
    liberar_numero_passivo as release_numero_passivo,
    reservar_numero_passivo as get_next_numero_passivo,
)

__all__ = [
    "get_numeros_disponiveis",
    "get_next_numero_passivo",
    "release_numero_passivo",
]

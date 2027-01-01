"""Busca e paginação das listas."""

import re

from django.core.paginator import Paginator
from django.db.models import Q

ITENS_POR_PAGINA = 25


def buscar_pessoa(queryset, termo, campo_nome, campo_cpf):
    """Filtra por parte do nome ou do CPF (com ou sem pontuação)."""
    termo = termo.strip()
    if not termo:
        return queryset
    # iregex, e não icontains: no SQLite o icontains não ignora maiúsculas em letras
    # acentuadas ("josé" não acharia "JOSÉ").
    filtro = Q(**{f"{campo_nome}__iregex": re.escape(termo)})
    filtro |= Q(**{f"{campo_cpf}__contains": termo})
    if re.fullmatch(r"\d{11}", termo):
        formatado = f"{termo[:3]}.{termo[3:6]}.{termo[6:9]}-{termo[9:]}"
        filtro |= Q(**{campo_cpf: formatado})
    return queryset.filter(filtro)


def paginar(request, queryset, parametro="page"):
    """
    Página pedida em ``?<parametro>=N`` (valores inválidos caem na primeira/última).
    ``link_base`` preserva os demais parâmetros, como a busca.
    """
    pagina = Paginator(queryset, ITENS_POR_PAGINA).get_page(request.GET.get(parametro))
    outros = request.GET.copy()
    outros.pop(parametro, None)
    pagina.link_base = f"?{outros.urlencode()}{'&' if outros else ''}{parametro}="
    return pagina

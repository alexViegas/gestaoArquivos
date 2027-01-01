from django.apps import apps
from django.db import transaction
from django.db.models import Max

TIPO_ALUNO = "A"
TIPO_PROFISSIONAL = "P"
TIPOS_VALIDOS = {TIPO_ALUNO, TIPO_PROFISSIONAL}


def validar_tipo(tipo):
    if tipo not in TIPOS_VALIDOS:
        raise ValueError(
            "Tipo de número passivo inválido. Use 'A' para aluno ou 'P' para profissional."
        )


def _get_model_for_tipo(tipo):
    # apps.get_model evita importação circular entre os apps.
    validar_tipo(tipo)
    if tipo == TIPO_ALUNO:
        return apps.get_model("estudantes", "Aluno_Arquivo")
    return apps.get_model("profissionais", "Profissional_Arquivo")


def _numeros_em_uso(model):
    return set(
        model.objects.exclude(localizacao_arquivo__isnull=True).values_list(
            "localizacao_arquivo", flat=True
        )
    )


def _proximo_sequencial(model):
    max_loc = model.objects.aggregate(max_loc=Max("localizacao_arquivo"))["max_loc"]
    return (max_loc or 0) + 1


def listar_numeros_disponiveis(tipo):
    """Números livres (reaproveitáveis) ou, se não houver, apenas o próximo sequencial."""
    from localizador.models import NumeroPassivoDisponivel

    model = _get_model_for_tipo(tipo)
    usados = _numeros_em_uso(model)
    numeros_livres = [
        numero
        for numero in NumeroPassivoDisponivel.objects.filter(tipo=tipo).values_list(
            "numero", flat=True
        )
        if numero not in usados
    ]
    if numeros_livres:
        return sorted(numeros_livres)
    return [_proximo_sequencial(model)]


@transaction.atomic
def reservar_numero_passivo(tipo):
    """Retorna o menor número livre (consumindo-o) ou o próximo sequencial."""
    from localizador.models import NumeroPassivoDisponivel

    model = _get_model_for_tipo(tipo)
    usados = _numeros_em_uso(model)

    for disponivel in (
        NumeroPassivoDisponivel.objects.select_for_update()
        .filter(tipo=tipo)
        .order_by("numero")
    ):
        numero = disponivel.numero
        disponivel.delete()
        # Registros "velhos" (número que já voltou a ser usado) são apenas descartados.
        if numero not in usados:
            return numero

    return _proximo_sequencial(model)


@transaction.atomic
def liberar_numero_passivo(numero, tipo):
    from localizador.models import NumeroPassivoDisponivel

    validar_tipo(tipo)
    if not numero:
        return None

    disponivel, _ = NumeroPassivoDisponivel.objects.get_or_create(
        numero=numero,
        tipo=tipo,
    )
    return disponivel


def numero_passivo_disponivel(numero, tipo):
    return numero in listar_numeros_disponiveis(tipo)

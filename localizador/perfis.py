"""
Perfis de acesso (grupos do Django), atribuídos ao usuário no /admin/.

- Consulta (ou nenhum perfil): vê tudo e gera capas, sem alterar nada.
- Secretaria: cadastra e edita; exclui apenas contatos e pendências.
- Administrador: faz tudo, inclusive excluir alunos, servidores, contratos e documentos.

Superusuários têm acesso total e são os únicos que gerenciam usuários.
"""

from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

CONSULTA = "Consulta"
SECRETARIA = "Secretaria"
ADMINISTRADOR = "Administrador"

_VER = ("view",)
_EDITAR = ("view", "add", "change")
_TUDO = ("view", "add", "change", "delete")

# perfil -> app -> model -> ações
PERFIS = {
    CONSULTA: {
        "estudantes": {"aluno_arquivo": _VER, "contato": _VER, "pendencia": _VER},
        "profissionais": {"profissional_arquivo": _VER, "contrato": _VER},
        "documentos": {"documentovinculado": _VER},
    },
    SECRETARIA: {
        "estudantes": {"aluno_arquivo": _EDITAR, "contato": _TUDO, "pendencia": _TUDO},
        "profissionais": {"profissional_arquivo": _EDITAR, "contrato": _EDITAR},
        "documentos": {"documentovinculado": _EDITAR},
    },
    ADMINISTRADOR: {
        "estudantes": {"aluno_arquivo": _TUDO, "contato": _TUDO, "pendencia": _TUDO},
        "profissionais": {"profissional_arquivo": _TUDO, "contrato": _TUDO},
        "documentos": {"documentovinculado": _TUDO},
        "localizador": {"numeropassivodisponivel": _TUDO},
    },
}


def criar_perfis(sender, using, **kwargs):
    """
    Roda após cada ``migrate``. Só preenche perfil que ainda não tem nenhuma permissão
    do app, para não desfazer ajustes feitos depois no /admin/.
    """
    from django.contrib.auth.models import Group, Permission

    for nome, apps_do_perfil in PERFIS.items():
        modelos = apps_do_perfil.get(sender.label)
        if not modelos:
            continue
        grupo, _ = Group.objects.using(using).get_or_create(name=nome)
        if grupo.permissions.filter(content_type__app_label=sender.label).exists():
            continue
        codigos = [f"{acao}_{modelo}" for modelo, acoes in modelos.items() for acao in acoes]
        grupo.permissions.add(*Permission.objects.using(using).filter(
            content_type__app_label=sender.label, codename__in=codigos,
        ))


def exigir(usuario, permissao):
    """Responde 403 se o usuário não tiver a permissão."""
    if not usuario.has_perm(permissao):
        raise PermissionDenied


def requer_permissao(permissao):
    """Sem login: vai para a tela de login. Logado sem permissão: 403."""
    def decorador(view):
        @login_required
        @wraps(view)
        def protegida(request, *args, **kwargs):
            exigir(request.user, permissao)
            return view(request, *args, **kwargs)
        return protegida
    return decorador

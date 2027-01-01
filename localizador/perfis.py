"""
Perfis de acesso (grupos do Django), atribuídos ao usuário no /admin/.

- Consulta (ou nenhum perfil): vê tudo e gera capas, sem alterar nada.
- Secretaria: cadastra e edita; exclui apenas contatos e pendências.
- Administrador: faz tudo, inclusive excluir alunos, servidores, contratos e documentos.

Superusuários têm acesso total e são os únicos que gerenciam usuários.
"""

from functools import wraps

from django.apps import apps as django_apps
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


def criar_perfis(sender, using, apps=django_apps, **kwargs):
    """
    Roda após cada ``migrate`` e cria os perfis que ainda não existem. Perfil existente
    nunca é alterado, para não devolver um acesso retirado depois no /admin/.
    """
    if sender.label != "documentos":
        return  # o sinal vem uma vez por app; no último, todas as permissões já existem
    try:
        Group = apps.get_model("auth", "Group")
        Permission = apps.get_model("auth", "Permission")
    except LookupError:
        return  # "migrate" parcial

    for nome, apps_do_perfil in PERFIS.items():
        permissoes = [
            Permission.objects.using(using).filter(
                content_type__app_label=app, codename=f"{acao}_{modelo}").first()
            for app, modelos in apps_do_perfil.items()
            for modelo, acoes in modelos.items()
            for acao in acoes
        ]
        if None in permissoes:
            continue  # "migrate" parcial: o perfil é criado quando as permissões existirem
        grupo, criado = Group.objects.using(using).get_or_create(name=nome)
        if criado:
            grupo.permissions.add(*permissoes)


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

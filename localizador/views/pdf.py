from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404

from ..models import Aluno_Arquivo, Profissional_Arquivo
from ..services.pdf_covers import gerar_capa_aluno, gerar_capa_profissional


def _resposta_pdf(conteudo, nome_arquivo):
    response = HttpResponse(conteudo, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="{nome_arquivo}"'
    return response


@login_required
def generate_student_cover_pdf(request, aluno_id):
    aluno = get_object_or_404(Aluno_Arquivo, pk=aluno_id)
    pendencias = list(aluno.pendencias.all())
    return _resposta_pdf(gerar_capa_aluno(aluno, pendencias), f'capa_aluno_{aluno.pk}.pdf')


@login_required
def generate_professional_cover_pdf(request, profissional_id):
    profissional = get_object_or_404(Profissional_Arquivo, pk=profissional_id)
    contratos = list(profissional.contratos.order_by('-dt_inicial'))  # mais recente primeiro
    return _resposta_pdf(
        gerar_capa_profissional(profissional, contratos),
        f'capa_servidor_{profissional.pk}.pdf',
    )

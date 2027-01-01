import os

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from estudantes.models import Aluno_Arquivo
from localizador.listagem import buscar_pessoa, paginar
from localizador.perfis import requer_permissao
from profissionais.models import Profissional_Arquivo

from .models import DocumentoVinculado


@login_required
def consultar_documentos_view(request):
    """Lista alunos e servidores que possuem documentos anexados (com busca por nome)."""
    query = request.GET.get('q', '').strip()

    alunos = (
        Aluno_Arquivo.objects.filter(documentos__isnull=False)
        .distinct().order_by('nome_aluno', 'pk').prefetch_related('documentos')
    )
    profissionais = (
        Profissional_Arquivo.objects.filter(documentos__isnull=False)
        .distinct().order_by('nome_profissional', 'pk').prefetch_related('documentos')
    )
    alunos = buscar_pessoa(alunos, query, 'nome_aluno', 'cpf')
    profissionais = buscar_pessoa(profissionais, query, 'nome_profissional', 'cpf')

    return render(request, 'documentos/consultar_documentos.html', {
        'query': query,
        'alunos': paginar(request, alunos, 'pagina_alunos'),
        'profissionais': paginar(request, profissionais, 'pagina_servidores'),
    })


@login_required
def visualizar_documento_view(request, documento_id):
    """
    Entrega o arquivo somente para usuários autenticados.
    (Os uploads não ficam expostos em uma URL pública /media/.)
    """
    documento = get_object_or_404(DocumentoVinculado, pk=documento_id)
    try:
        arquivo = documento.arquivo.open('rb')
    except (FileNotFoundError, ValueError):
        raise Http404('Arquivo não encontrado.')
    return FileResponse(
        arquivo,
        as_attachment=False,
        filename=os.path.basename(documento.arquivo.name),
    )


@requer_permissao('documentos.delete_documentovinculado')
def delete_documento_vinculado_view(request, documento_id):
    documento = get_object_or_404(DocumentoVinculado, pk=documento_id)

    alvo = documento.content_object
    if isinstance(alvo, Aluno_Arquivo):
        cancel_url = reverse('student_personal_data_edit', kwargs={'aluno_id': documento.object_id})
    elif isinstance(alvo, Profissional_Arquivo):
        cancel_url = reverse('professional_personal_data_edit',
                             kwargs={'profissional_id': documento.object_id})
    else:
        cancel_url = reverse('select_category')

    if request.method == 'POST':
        documento.delete()  # o arquivo físico é removido pelo signal post_delete
        messages.success(request, 'Documento excluído com sucesso!')
        return redirect(cancel_url)

    return render(request, 'documentos/documento_delete_confirm.html', {
        'documento': documento,
        'cancel_url': cancel_url,
    })

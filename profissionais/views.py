from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from documentos.forms import DocumentoVinculadoForm
from localizador.listagem import buscar_pessoa, paginar
from localizador.perfis import exigir, requer_permissao
from localizador.services.pdf_covers import gerar_capa_profissional
from localizador.services.respostas import resposta_pdf

from .forms import ContratoForm, ProfissionalArquivoForm
from .models import Contrato, Profissional_Arquivo


def _post_ou_none(request):
    return request.POST if request.method == 'POST' else None


def _lista_de_servidores(request):
    query = request.GET.get('q', '').strip()
    profissionais = buscar_pessoa(
        Profissional_Arquivo.objects.order_by('nome_profissional', 'pk'),
        query, 'nome_profissional', 'cpf',
    )
    return {'profissionais': paginar(request, profissionais), 'query': query}


# --- Consultas ---
@login_required
def professional_dashboard(request):
    return render(request, 'profissionais/professional_dashboard.html')


@login_required
def professional_file_location_view(request):
    return render(request, 'profissionais/professional_file_location.html',
                  _lista_de_servidores(request))


@login_required
def professional_contracts_view(request):
    contratos = Contrato.objects.select_related('profissional_arquivo').order_by(
        'profissional_arquivo__nome_profissional', '-dt_inicial', 'pk'
    )
    query = request.GET.get('q', '').strip()
    contratos = buscar_pessoa(
        contratos, query, 'profissional_arquivo__nome_profissional', 'profissional_arquivo__cpf'
    )
    return render(request, 'profissionais/professional_contracts.html',
                  {'contratos': paginar(request, contratos), 'query': query})


# --- Dados pessoais / documentos ---
@login_required
def professional_personal_data_maintenance_view(request, profissional_id=None):
    exigir(request.user, f"profissionais.{'change' if profissional_id else 'add'}_profissional_arquivo")
    profissional = (
        get_object_or_404(Profissional_Arquivo, pk=profissional_id) if profissional_id else None
    )
    form = ProfissionalArquivoForm(instance=profissional)
    document_form = DocumentoVinculadoForm() if profissional else None

    if request.method == 'POST':
        if 'save_profissional' in request.POST:
            form = ProfissionalArquivoForm(request.POST, instance=profissional)
            if form.is_valid():
                novo = profissional is None
                profissional_salvo = form.save(commit=False)
                if novo:
                    profissional_salvo.usuario = request.user  # a view já exige login
                # localizacao_arquivo vazia é preenchida automaticamente no save() do model
                profissional_salvo.save()
                messages.success(request, 'Dados do servidor salvos com sucesso!')
                if novo:
                    return redirect('generate_professional_cover',
                                    profissional_id=profissional_salvo.pk)
                return redirect('professional_personal_data_edit',
                                profissional_id=profissional_salvo.pk)
            messages.error(request, 'Por favor, corrija os erros no formulário do servidor.')

        elif 'upload_documento' in request.POST and profissional:
            exigir(request.user, 'documentos.add_documentovinculado')
            document_form = DocumentoVinculadoForm(request.POST, request.FILES)
            if document_form.is_valid():
                doc = document_form.save(commit=False)
                doc.content_object = profissional
                doc.save()
                messages.success(request, 'Documento enviado com sucesso!')
                return redirect('professional_personal_data_edit', profissional_id=profissional.pk)
            messages.error(request, 'Erro ao enviar o documento.')

    context = {
        'form': form,
        'profissional': profissional,
        'document_form': document_form,
        'documents': profissional.documentos.order_by('-data_upload') if profissional else [],
    }
    return render(request, 'profissionais/professional_personal_data_maintenance_form.html', context)


@login_required
def professional_personal_data_maintenance_list_view(request):
    return render(request, 'profissionais/professional_personal_data_maintenance_list.html',
                  _lista_de_servidores(request))


@requer_permissao('profissionais.delete_profissional_arquivo')
def professional_personal_data_delete_view(request, profissional_id):
    profissional = get_object_or_404(Profissional_Arquivo, pk=profissional_id)
    if request.method == 'POST':
        # Contratos e documentos (inclusive os arquivos físicos) são removidos em cascata.
        profissional.delete()
        messages.success(request, 'Servidor e documentos vinculados excluídos com sucesso!')
        return redirect('professional_personal_data_maintenance_list')
    return render(request, 'profissionais/professional_personal_data_delete_confirm.html',
                  {'profissional': profissional})


# --- Contratos ---
@login_required
def professional_contracts_maintenance_view(request, profissional_id, contrato_id=None):
    exigir(request.user, f"profissionais.{'change' if contrato_id else 'add'}_contrato")
    profissional = get_object_or_404(Profissional_Arquivo, pk=profissional_id)
    contrato = (
        get_object_or_404(Contrato, pk=contrato_id, profissional_arquivo=profissional)
        if contrato_id else None
    )
    form = ContratoForm(_post_ou_none(request), instance=contrato)

    if request.method == 'POST':
        if form.is_valid():
            contrato_salvo = form.save(commit=False)
            contrato_salvo.profissional_arquivo = profissional
            contrato_salvo.save()
            messages.success(request, 'Contrato salvo com sucesso!')
            return redirect('professional_contracts_maintenance_list',
                            profissional_id=profissional.pk)
        messages.error(request, 'Por favor, corrija os erros abaixo.')

    return render(request, 'profissionais/professional_contracts_maintenance_form.html',
                  {'form': form, 'profissional': profissional, 'contrato': contrato})


@login_required
def professional_contracts_maintenance_list_view(request, profissional_id):
    profissional = get_object_or_404(Profissional_Arquivo, pk=profissional_id)
    contratos = Contrato.objects.filter(profissional_arquivo=profissional).order_by('-dt_inicial', 'pk')
    return render(request, 'profissionais/professional_contracts_maintenance_list.html',
                  {'profissional': profissional, 'contratos': paginar(request, contratos)})


@requer_permissao('profissionais.delete_contrato')
def professional_contract_delete_view(request, profissional_id, contrato_id):
    profissional = get_object_or_404(Profissional_Arquivo, pk=profissional_id)
    contrato = get_object_or_404(Contrato, pk=contrato_id, profissional_arquivo=profissional)
    if request.method == 'POST':
        contrato.delete()
        messages.success(request, 'Contrato excluído com sucesso!')
        return redirect('professional_contracts_maintenance_list', profissional_id=profissional.pk)
    return render(request, 'profissionais/professional_contract_delete_confirm.html',
                  {'profissional': profissional, 'contrato': contrato})


# --- Capa em PDF ---
@login_required
def generate_professional_cover_pdf(request, profissional_id):
    profissional = get_object_or_404(Profissional_Arquivo, pk=profissional_id)
    contratos = list(profissional.contratos.order_by('-dt_inicial'))  # mais recente primeiro
    return resposta_pdf(
        gerar_capa_profissional(profissional, contratos),
        f'capa_servidor_{profissional.pk}.pdf',
    )

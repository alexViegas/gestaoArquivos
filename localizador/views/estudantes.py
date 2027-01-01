from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from ..forms import AlunoArquivoForm, ContatoForm, DocumentoVinculadoForm, PendenciaForm
from ..models import Aluno_Arquivo, Contato, Pendencia


def _post_ou_none(request):
    return request.POST if request.method == 'POST' else None


# --- Consultas ---
@login_required
def student_dashboard(request):
    return render(request, 'estudantes/student_dashboard.html')


@login_required
def student_file_location_view(request):
    alunos = Aluno_Arquivo.objects.order_by('nome_aluno')
    return render(request, 'estudantes/student_file_location.html', {'alunos': alunos})


@login_required
def student_contacts_view(request):
    contatos = Contato.objects.select_related('aluno_arquivo').order_by(
        'aluno_arquivo__nome_aluno', 'pessoa_contato'
    )
    return render(request, 'estudantes/student_contacts.html', {'contatos': contatos})


@login_required
def student_pendencies_view(request):
    pendencias = Pendencia.objects.select_related('aluno_arquivo').order_by(
        'aluno_arquivo__nome_aluno', '-dt_lancamento_pendencia'
    )
    return render(request, 'estudantes/student_pendencies.html', {'pendencias': pendencias})


# --- Dados pessoais / documentos ---
@login_required
def student_personal_data_maintenance_view(request, aluno_id=None):
    aluno = get_object_or_404(Aluno_Arquivo, pk=aluno_id) if aluno_id else None
    form = AlunoArquivoForm(instance=aluno)
    document_form = DocumentoVinculadoForm() if aluno else None

    if request.method == 'POST':
        if 'save_aluno' in request.POST:
            form = AlunoArquivoForm(request.POST, instance=aluno)
            if form.is_valid():
                novo = aluno is None
                aluno_salvo = form.save(commit=False)
                if novo:
                    aluno_salvo.usuario = request.user  # a view já exige login
                aluno_salvo.save()
                messages.success(request, 'Dados do aluno salvos com sucesso!')
                if novo:
                    return redirect('generate_student_cover', aluno_id=aluno_salvo.pk)
                return redirect('student_personal_data_edit', aluno_id=aluno_salvo.pk)
            messages.error(request, 'Por favor, corrija os erros no formulário do aluno.')

        elif 'upload_documento' in request.POST and aluno:
            document_form = DocumentoVinculadoForm(request.POST, request.FILES)
            if document_form.is_valid():
                doc = document_form.save(commit=False)
                doc.content_object = aluno
                doc.save()
                messages.success(request, 'Documento enviado com sucesso!')
                return redirect('student_personal_data_edit', aluno_id=aluno.pk)
            messages.error(request, 'Erro ao enviar o documento.')

    context = {
        'form': form,
        'aluno': aluno,
        'document_form': document_form,
        'documents': aluno.documentos.order_by('-data_upload') if aluno else [],
    }
    return render(request, 'estudantes/student_personal_data_maintenance_form.html', context)


@login_required
def student_personal_data_maintenance_list_view(request):
    alunos = Aluno_Arquivo.objects.order_by('nome_aluno')
    return render(request, 'estudantes/student_personal_data_maintenance_list.html', {'alunos': alunos})


@login_required
def student_personal_data_delete_view(request, aluno_id):
    aluno = get_object_or_404(Aluno_Arquivo, pk=aluno_id)
    if request.method == 'POST':
        # Contatos, pendências e documentos (inclusive os arquivos físicos) são removidos em cascata.
        aluno.delete()
        messages.success(request, 'Aluno e documentos vinculados excluídos com sucesso!')
        return redirect('student_personal_data_maintenance_list')
    return render(request, 'estudantes/student_personal_data_delete_confirm.html', {'aluno': aluno})


# --- Contatos ---
@login_required
def student_contacts_maintenance_view(request, aluno_id, contato_id=None):
    aluno = get_object_or_404(Aluno_Arquivo, pk=aluno_id)
    contato = get_object_or_404(Contato, pk=contato_id, aluno_arquivo=aluno) if contato_id else None
    form = ContatoForm(_post_ou_none(request), instance=contato)

    if request.method == 'POST':
        if form.is_valid():
            contato_salvo = form.save(commit=False)
            contato_salvo.aluno_arquivo = aluno
            contato_salvo.save()
            messages.success(request, 'Contato salvo com sucesso!')
            return redirect('student_contacts_maintenance_list', aluno_id=aluno.pk)
        messages.error(request, 'Por favor, corrija os erros abaixo.')

    return render(request, 'estudantes/student_contacts_maintenance_form.html',
                  {'form': form, 'aluno': aluno, 'contato': contato})


@login_required
def student_contacts_maintenance_list_view(request, aluno_id):
    aluno = get_object_or_404(Aluno_Arquivo, pk=aluno_id)
    contatos = Contato.objects.filter(aluno_arquivo=aluno).order_by('pessoa_contato')
    return render(request, 'estudantes/student_contacts_maintenance_list.html',
                  {'aluno': aluno, 'contatos': contatos})


@login_required
def student_contact_delete_view(request, aluno_id, contato_id):
    aluno = get_object_or_404(Aluno_Arquivo, pk=aluno_id)
    contato = get_object_or_404(Contato, pk=contato_id, aluno_arquivo=aluno)
    if request.method == 'POST':
        contato.delete()
        messages.success(request, 'Contato excluído com sucesso!')
        return redirect('student_contacts_maintenance_list', aluno_id=aluno.pk)
    return render(request, 'estudantes/student_contact_delete_confirm.html',
                  {'aluno': aluno, 'contato': contato})


# --- Pendências ---
@login_required
def student_pendencies_maintenance_view(request, aluno_id, pendencia_id=None):
    aluno = get_object_or_404(Aluno_Arquivo, pk=aluno_id)
    pendencia = get_object_or_404(Pendencia, pk=pendencia_id, aluno_arquivo=aluno) if pendencia_id else None
    form = PendenciaForm(_post_ou_none(request), instance=pendencia)

    if request.method == 'POST':
        if form.is_valid():
            pendencia_salva = form.save(commit=False)
            pendencia_salva.aluno_arquivo = aluno
            pendencia_salva.save()
            messages.success(request, 'Pendência salva com sucesso!')
            return redirect('student_pendencies_maintenance_list', aluno_id=aluno.pk)
        messages.error(request, 'Por favor, corrija os erros abaixo.')

    return render(request, 'estudantes/student_pendencies_maintenance_form.html',
                  {'form': form, 'aluno': aluno, 'pendencia': pendencia})


@login_required
def student_pendencies_maintenance_list_view(request, aluno_id):
    aluno = get_object_or_404(Aluno_Arquivo, pk=aluno_id)
    pendencias = Pendencia.objects.filter(aluno_arquivo=aluno).order_by('-dt_lancamento_pendencia')
    return render(request, 'estudantes/student_pendencies_maintenance_list.html',
                  {'aluno': aluno, 'pendencias': pendencias})


@login_required
def student_pendency_delete_view(request, aluno_id, pendencia_id):
    aluno = get_object_or_404(Aluno_Arquivo, pk=aluno_id)
    pendencia = get_object_or_404(Pendencia, pk=pendencia_id, aluno_arquivo=aluno)
    if request.method == 'POST':
        pendencia.delete()
        messages.success(request, 'Pendência excluída com sucesso!')
        return redirect('student_pendencies_maintenance_list', aluno_id=aluno.pk)
    return render(request, 'estudantes/student_pendency_delete_confirm.html',
                  {'aluno': aluno, 'pendencia': pendencia})

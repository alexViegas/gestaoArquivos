from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import RedirectView

from .views import documentos, estudantes, pdf, profissionais, sistema

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='login', permanent=False)),
    path('health/', sistema.health_check, name='health_check'),

    path('login/', auth_views.LoginView.as_view(
        template_name='localizador/login.html',
        redirect_authenticated_user=True,
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('selecionar_categoria/', sistema.select_category, name='select_category'),

    # Student URLs
    path('estudante/painel/', estudantes.student_dashboard, name='student_dashboard'),
    path('estudante/localizacao/', estudantes.student_file_location_view, name='student_file_location'),
    path('estudante/contatos/ver/', estudantes.student_contacts_view, name='student_contacts'),
    path('estudante/pendencias/ver/', estudantes.student_pendencies_view, name='student_pendencies'),

    # Student Personal Data Maintenance
    path('estudante/manutencao/dados_pessoais/listar/', estudantes.student_personal_data_maintenance_list_view, name='student_personal_data_maintenance_list'),
    path('estudante/manutencao/dados_pessoais/novo/', estudantes.student_personal_data_maintenance_view, name='student_personal_data_create'),
    path('estudante/manutencao/dados_pessoais/editar/<int:aluno_id>/', estudantes.student_personal_data_maintenance_view, name='student_personal_data_edit'),
    path('estudante/manutencao/dados_pessoais/apagar/<int:aluno_id>/', estudantes.student_personal_data_delete_view, name='student_personal_data_delete'),
    path('estudante/gerar_capa/<int:aluno_id>/', pdf.generate_student_cover_pdf, name='generate_student_cover'),

    # Student Contacts Maintenance
    path('estudante/<int:aluno_id>/contatos/listar/', estudantes.student_contacts_maintenance_list_view, name='student_contacts_maintenance_list'),
    path('estudante/<int:aluno_id>/contatos/novo/', estudantes.student_contacts_maintenance_view, name='student_contacts_create'),
    path('estudante/<int:aluno_id>/contatos/editar/<int:contato_id>/', estudantes.student_contacts_maintenance_view, name='student_contacts_edit'),
    path('estudante/<int:aluno_id>/contatos/apagar/<int:contato_id>/', estudantes.student_contact_delete_view, name='student_contact_delete'),

    # Student Pendencies Maintenance
    path('estudante/<int:aluno_id>/pendencias/listar/', estudantes.student_pendencies_maintenance_list_view, name='student_pendencies_maintenance_list'),
    path('estudante/<int:aluno_id>/pendencias/novo/', estudantes.student_pendencies_maintenance_view, name='student_pendencies_create'),
    path('estudante/<int:aluno_id>/pendencias/editar/<int:pendencia_id>/', estudantes.student_pendencies_maintenance_view, name='student_pendencies_edit'),
    path('estudante/<int:aluno_id>/pendencias/apagar/<int:pendencia_id>/', estudantes.student_pendency_delete_view, name='student_pendency_delete'),

    # Professional URLs
    path('profissional/painel/', profissionais.professional_dashboard, name='professional_dashboard'),
    path('profissional/localizacao/', profissionais.professional_file_location_view, name='professional_file_location'),
    path('profissional/contratos/ver/', profissionais.professional_contracts_view, name='professional_contracts'),
    path('profissional/gerar_capa/<int:profissional_id>/', pdf.generate_professional_cover_pdf, name='generate_professional_cover'),

    # Professional Personal Data Maintenance
    path('profissional/manutencao/dados_pessoais/listar/', profissionais.professional_personal_data_maintenance_list_view, name='professional_personal_data_maintenance_list'),
    path('profissional/manutencao/dados_pessoais/novo/', profissionais.professional_personal_data_maintenance_view, name='professional_personal_data_create'),
    path('profissional/manutencao/dados_pessoais/editar/<int:profissional_id>/', profissionais.professional_personal_data_maintenance_view, name='professional_personal_data_edit'),
    path('profissional/manutencao/dados_pessoais/apagar/<int:profissional_id>/', profissionais.professional_personal_data_delete_view, name='professional_personal_data_delete'),

    # Professional Contracts Maintenance
    path('profissional/<int:profissional_id>/contratos/listar/', profissionais.professional_contracts_maintenance_list_view, name='professional_contracts_maintenance_list'),
    path('profissional/<int:profissional_id>/contratos/novo/', profissionais.professional_contracts_maintenance_view, name='professional_contracts_create'),
    path('profissional/<int:profissional_id>/contratos/editar/<int:contrato_id>/', profissionais.professional_contracts_maintenance_view, name='professional_contracts_edit'),
    path('profissional/<int:profissional_id>/contratos/apagar/<int:contrato_id>/', profissionais.professional_contract_delete_view, name='professional_contract_delete'),

    # Documentos vinculados (estudantes e servidores)
    path('documentos/', documentos.consultar_documentos_view, name='consultar_documentos'),
    path('documento/ver/<int:documento_id>/', documentos.visualizar_documento_view, name='view_documento_vinculado'),
    path('documento/deletar/<int:documento_id>/', documentos.delete_documento_vinculado_view, name='delete_documento_vinculado'),
]

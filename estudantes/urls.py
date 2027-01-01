from django.urls import path

from . import views

urlpatterns = [
    path('estudante/painel/', views.student_dashboard, name='student_dashboard'),
    path('estudante/localizacao/', views.student_file_location_view, name='student_file_location'),
    path('estudante/contatos/ver/', views.student_contacts_view, name='student_contacts'),
    path('estudante/pendencias/ver/', views.student_pendencies_view, name='student_pendencies'),
    path('estudante/manutencao/dados_pessoais/listar/', views.student_personal_data_maintenance_list_view, name='student_personal_data_maintenance_list'),
    path('estudante/manutencao/dados_pessoais/novo/', views.student_personal_data_maintenance_view, name='student_personal_data_create'),
    path('estudante/manutencao/dados_pessoais/editar/<int:aluno_id>/', views.student_personal_data_maintenance_view, name='student_personal_data_edit'),
    path('estudante/manutencao/dados_pessoais/apagar/<int:aluno_id>/', views.student_personal_data_delete_view, name='student_personal_data_delete'),
    path('estudante/gerar_capa/<int:aluno_id>/', views.generate_student_cover_pdf, name='generate_student_cover'),
    path('estudante/<int:aluno_id>/contatos/listar/', views.student_contacts_maintenance_list_view, name='student_contacts_maintenance_list'),
    path('estudante/<int:aluno_id>/contatos/novo/', views.student_contacts_maintenance_view, name='student_contacts_create'),
    path('estudante/<int:aluno_id>/contatos/editar/<int:contato_id>/', views.student_contacts_maintenance_view, name='student_contacts_edit'),
    path('estudante/<int:aluno_id>/contatos/apagar/<int:contato_id>/', views.student_contact_delete_view, name='student_contact_delete'),
    path('estudante/<int:aluno_id>/pendencias/listar/', views.student_pendencies_maintenance_list_view, name='student_pendencies_maintenance_list'),
    path('estudante/<int:aluno_id>/pendencias/novo/', views.student_pendencies_maintenance_view, name='student_pendencies_create'),
    path('estudante/<int:aluno_id>/pendencias/editar/<int:pendencia_id>/', views.student_pendencies_maintenance_view, name='student_pendencies_edit'),
    path('estudante/<int:aluno_id>/pendencias/apagar/<int:pendencia_id>/', views.student_pendency_delete_view, name='student_pendency_delete'),
]

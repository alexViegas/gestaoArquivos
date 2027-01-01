from django.urls import path

from . import views

urlpatterns = [
    path('profissional/painel/', views.professional_dashboard, name='professional_dashboard'),
    path('profissional/localizacao/', views.professional_file_location_view, name='professional_file_location'),
    path('profissional/contratos/ver/', views.professional_contracts_view, name='professional_contracts'),
    path('profissional/gerar_capa/<int:profissional_id>/', views.generate_professional_cover_pdf, name='generate_professional_cover'),
    path('profissional/manutencao/dados_pessoais/listar/', views.professional_personal_data_maintenance_list_view, name='professional_personal_data_maintenance_list'),
    path('profissional/manutencao/dados_pessoais/novo/', views.professional_personal_data_maintenance_view, name='professional_personal_data_create'),
    path('profissional/manutencao/dados_pessoais/editar/<int:profissional_id>/', views.professional_personal_data_maintenance_view, name='professional_personal_data_edit'),
    path('profissional/manutencao/dados_pessoais/apagar/<int:profissional_id>/', views.professional_personal_data_delete_view, name='professional_personal_data_delete'),
    path('profissional/<int:profissional_id>/contratos/listar/', views.professional_contracts_maintenance_list_view, name='professional_contracts_maintenance_list'),
    path('profissional/<int:profissional_id>/contratos/novo/', views.professional_contracts_maintenance_view, name='professional_contracts_create'),
    path('profissional/<int:profissional_id>/contratos/editar/<int:contrato_id>/', views.professional_contracts_maintenance_view, name='professional_contracts_edit'),
    path('profissional/<int:profissional_id>/contratos/apagar/<int:contrato_id>/', views.professional_contract_delete_view, name='professional_contract_delete'),
]

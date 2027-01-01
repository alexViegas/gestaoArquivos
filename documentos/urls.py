from django.urls import path

from . import views

urlpatterns = [
    path('documentos/', views.consultar_documentos_view, name='consultar_documentos'),
    path('documento/ver/<int:documento_id>/', views.visualizar_documento_view, name='view_documento_vinculado'),
    path('documento/deletar/<int:documento_id>/', views.delete_documento_vinculado_view, name='delete_documento_vinculado'),
]

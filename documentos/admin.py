from django.contrib import admin

from .models import DocumentoVinculado


@admin.register(DocumentoVinculado)
class DocumentoVinculadoAdmin(admin.ModelAdmin):
    list_display = ("nome_arquivo", "tipo_arquivo", "content_type", "object_id", "data_upload")
    list_filter = ("content_type", "tipo_arquivo")
    search_fields = ("nome_arquivo", "descricao")

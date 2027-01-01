from django.contrib import admin

from .models import Contrato, Profissional_Arquivo


@admin.register(Profissional_Arquivo)
class ProfissionalArquivoAdmin(admin.ModelAdmin):
    list_display = ("nome_profissional", "cpf", "localizacao_arquivo", "status_arquivo_profissional", "usuario")
    list_filter = ("status_arquivo_profissional",)
    search_fields = ("nome_profissional", "cpf")
    ordering = ("nome_profissional",)


@admin.register(Contrato)
class ContratoAdmin(admin.ModelAdmin):
    list_display = ("profissional_arquivo", "matricula", "funcao", "dt_inicial", "dt_final", "tipo_contrato")
    list_filter = ("tipo_contrato",)
    search_fields = ("profissional_arquivo__nome_profissional", "matricula", "funcao")
